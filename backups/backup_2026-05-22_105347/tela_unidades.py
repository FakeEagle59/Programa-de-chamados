import streamlit as st
import pandas as pd
from datetime import date
from database import get_db_chamados
from config import CORES

def get_badge_html(status):
    """Gera o selo de status sendo flexível com o texto"""
    c = CORES
    status_str = str(status)
    
    if "Aguardando Recebimento" in status_str:
        icone, cor, texto = "📥", c['status_aguardando'], "FILA"
    elif "Devolvido" in status_str:
        icone, cor, texto = "🏁", c['status_devolvido'], "FINALIZADO"
    elif "Pronto" in status_str:
        icone, cor, texto = "✅", c['status_pronto'], "PRONTO"
    elif "Estoque" in status_str:
        icone, cor, texto = "📦", c['status_estoque'], "PEÇA"
    else:
        icone, cor, texto = "🛠️", c['status_bancada'], "BANCADA"
    
    return f"<span style='background:{cor};color:white;padding:4px 12px;border-radius:20px;font-size:11px;font-weight:bold;white-space:nowrap;'>{icone} {texto}</span>"

def tela_unidades():
    st.title("🏢 Visualização por Unidades")
    
    with get_db_chamados() as conn:
        df = pd.read_sql_query("SELECT * FROM retiradas ORDER BY unidade, setor, id DESC", conn)

    if df.empty:
        st.info("Nenhum registro encontrado.")
        return

    # --- ÁREA DE FILTROS ---
    st.subheader("🔍 Filtros de Busca")
    col_filt1, col_filt2, col_filt3, col_filt4 = st.columns(4)
    
    # Preparar opções de filtro
    u_list = ["Todas"] + sorted(df['unidade'].unique().tolist())
    s_list = ["Todos"] + sorted(df['setor'].unique().tolist())
    e_list = ["Todos"] + sorted(df['equipamento'].unique().tolist())
    t_list = ["Todos"] + sorted(df['tecnico_suporte'].unique().tolist())
    
    with col_filt1:
        f_und = st.selectbox("🏢 Unidade:", u_list, key="filter_unidade_pag")
    
    with col_filt2:
        f_setor = st.selectbox("🏭 Setor:", s_list, key="filter_setor_pag")
    
    with col_filt3:
        f_equip = st.selectbox("💻 Equipamento:", e_list, key="filter_equip_pag")
    
    with col_filt4:
        f_tec = st.selectbox("👤 Técnico:", t_list, key="filter_tec_pag")

    # Aplicar filtros
    df_f = df.copy()
    if f_und != "Todas": 
        df_f = df_f[df_f['unidade'] == f_und]
    if f_setor != "Todos": 
        df_f = df_f[df_f['setor'] == f_setor]
    if f_equip != "Todos": 
        df_f = df_f[df_f['equipamento'] == f_equip]
    if f_tec != "Todos": 
        df_f = df_f[df_f['tecnico_suporte'] == f_tec]

    if df_f.empty:
        st.warning("Nenhum registro encontrado com os filtros selecionados.")
        return

    st.divider()
    
    # Agrupar por unidade
    unidades = sorted(df_f['unidade'].unique().tolist())
    
    for unidade in unidades:
        df_unidade = df_f[df_f['unidade'] == unidade]
        
        # Expandir unidade
        with st.expander(f"🏢 **{unidade}** ({len(df_unidade)} O.S.)", expanded=False):
            
            # Agrupar por setor dentro da unidade
            setores = sorted(df_unidade['setor'].unique().tolist())
            
            for setor in setores:
                df_setor = df_unidade[df_unidade['setor'] == setor]
                
                # Subexpander para setor
                with st.expander(f"📍 {setor} — {len(df_setor)} O.S.", expanded=False):
                    
                    # Listar O.S. dentro do setor
                    for item in df_setor.itertuples():
                        titulo = f"O.S. {item.os_retirada} — {item.equipamento}"
                        badge = get_badge_html(item.status_global)
                        
                        # Expandir cada O.S.
                        with st.expander(titulo, expanded=False):
                            c1, c2 = st.columns([3, 1])
                            
                            with c1:
                                st.markdown(f"**O.S. {item.os_retirada}**  \
                                            <span style='color:{CORES['placeholder']};'>| {item.equipamento}</span>", 
                                            unsafe_allow_html=True)
                                st.write(f"👤 Retirado por: **{item.tecnico_suporte}** — 📅 {item.data_chamado}")
                                st.write(f"🏭 Setor: **{item.setor}**")
                            
                            with c2:
                                st.markdown(badge, unsafe_allow_html=True)
                            
                            st.divider()
                            
                            # Detalhes adicionais
                            entrega_html = ""
                            if "Devolvido" in str(item.status_global):
                                os_ent = getattr(item, 'os_entrega', '-')
                                dt_ent = getattr(item, 'data_entrega', '-')
                                tec_ent = getattr(item, 'tecnico_entrega', '-')
                                entrega_html = f"""
<div style="margin-top:10px; padding:10px; background-color:#21262d; border-radius:8px; border:1px dashed {CORES['borda_card']};">
<span style="color:{CORES['placeholder']}; font-size:11px; font-weight:bold;">🚚 INFORMAÇÕES DE ENTREGA FINAL</span><br>
<div style="display:grid; grid-template-columns: 1fr 1fr 1fr; gap:10px; margin-top:5px; font-size:12px;">
<div><span style="color:{CORES['placeholder']};">O.S. Entrega:</span><br><b>{os_ent}</b></div>
<div><span style="color:{CORES['placeholder']};">Data Entrega:</span><br><b>{dt_ent}</b></div>
<div><span style="color:{CORES['placeholder']};">Entregue por:</span><br><b>{tec_ent}</b></div>
</div>
</div>"""
                            
                            detalhes_html = f"""
<div style="margin-top:10px; padding:12px; background-color:{CORES['fundo_container']}; border-radius:8px; border:1px solid {CORES['borda_card']};">
<div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap:12px; font-size:13px; color:{CORES['texto_input']};">
<div><span style="color:{CORES['placeholder']};">📍 Unidade:</span><br><b>{item.unidade}</b></div>
<div><span style="color:{CORES['placeholder']};">🏭 Setor:</span><br><b>{item.setor}</b></div>
<div><span style="color:{CORES['placeholder']};">👤 Retirado por:</span><br><b>{item.tecnico_suporte}</b></div>
<div><span style="color:{CORES['placeholder']};">📅 Data Retirada:</span><br><b>{item.data_chamado}</b></div>
</div>
{entrega_html}
</div>"""
                            
                            st.markdown(detalhes_html, unsafe_allow_html=True)
