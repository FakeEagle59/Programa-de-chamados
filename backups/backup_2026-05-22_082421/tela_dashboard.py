import streamlit as st
from datetime import datetime
from database import get_db_chamados
from ui_components import renderizar_acoes_do_cartao

# ==========================================
# TELA: DASHBOARD (PAINEL CENTRAL)
# ==========================================
def tela_dashboard():
    # Cabeçalho com título e botão de atualizar
    c_titulo, c_botao = st.columns([8, 2])
    c_titulo.title("📊 Painel Central de Chamados")
    if c_botao.button("🔄 Atualizar Painel", use_container_width=True):
        st.rerun()
    
    # Seção de filtros
    st.markdown("**🔍 Filtros e Busca**")
    cf1, cf2, cf3 = st.columns([2, 1, 1])
    
    f_os = cf1.text_input("Pesquisar O.S. ou Unidade", key="f_geral")
    f_stat = cf2.selectbox(
        "Status", 
        ["Todos", "Na Bancada", "Aguardando Estoque", "Pronto para Devolução", "Devolvido"]
    )
    
    # Filtro de mês
    meses_opcoes = [
        "Todos os Meses", "01 - Janeiro", "02 - Fevereiro", "03 - Março", 
        "04 - Abril", "05 - Maio", "06 - Junho", "07 - Julho", "08 - Agosto", 
        "09 - Setembro", "10 - Outubro", "11 - Novembro", "12 - Dezembro"
    ]
    
    mes_atual = datetime.now().strftime("%m")
    idx_mes_atual = int(mes_atual)  # Ex: "04" -> index 4
    
    f_mes = cf3.selectbox("Mês de Referência", meses_opcoes, index=idx_mes_atual)
    
    st.divider()
    
    # Busca os dados
    with get_db_chamados() as conn:
        import pandas as pd
        df = pd.read_sql_query(
            "SELECT * FROM retiradas ORDER BY CASE WHEN status_global != 'Devolvido' THEN 1 ELSE 2 END, id DESC",
            conn
        )
    
    # Aplica filtros
    if not df.empty:
        # Filtro de busca por texto
        if f_os:
            df = df[
                df['os_retirada'].str.contains(f_os, case=False, na=False) |
                df['unidade'].str.contains(f_os, case=False, na=False)
            ]
        
        # Filtro de status
        if f_stat != "Todos":
            df = df[df['status_global'].str.contains(f_stat, case=False, na=False)]
        
        # Filtro de mês
        if f_mes != "Todos os Meses":
            num_mes = f_mes.split(" - ")[0]  # "04 - Abril" -> "04"
            df = df[df['data_chamado'].str.contains(f"-{num_mes}-", na=False)]

        # Contador de resultados
        st.caption(f"Mostrando {len(df)} registro(s) encontrado(s).")

        # Renderiza cada card
        for _, row in df.iterrows():
            # Define ícone baseado no status
            status = row['status_global']
            if "Devolvido" in status:
                icone = "🏁"
            elif "Pronto" in status:
                icone = "✅"
            elif "Estoque" in status:
                icone = "📦"
            else:
                icone = "🛠️"
            
            titulo = f"{icone} O.S. {row['os_retirada']} - {row['equipamento']} | {row['unidade']} ({status})"
            
            with st.expander(titulo):
                renderizar_acoes_do_cartao(row, st.session_state.perfil)
    else:
        st.info("Nenhum equipamento registrado ou encontrado para este filtro.")