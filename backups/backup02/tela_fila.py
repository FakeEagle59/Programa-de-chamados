import streamlit as st
import pandas as pd
from database import get_db_chamados

def tela_fila():
    st.title("⏳ Fila de Espera (Triagem)")
    st.info("Equipamentos que o Suporte retirou e estão aguardando o técnico da Assistência pegar.")
    
    with get_db_chamados() as conn:
        # O banco de dados filtra e traz APENAS o que está aguardando
        df = pd.read_sql_query("SELECT * FROM retiradas WHERE status_global = 'Aguardando Recebimento' ORDER BY id ASC", conn)
    
    if not df.empty:
        for _, row in df.iterrows():
            with st.expander(f"📥 O.S. Retirada: {row['os_retirada']} - {row['equipamento']} ({row['unidade']})"):
                # Mostra o defeito que o Suporte anotou
                st.write(f"**Defeito Relatado:** {row['defeito_relatado']}")
                st.write(f"**Setor:** {row['setor']}")
                
                # === FORMULÁRIO DE ENTRADA NA ASSISTÊNCIA ===
                with st.form(key=f"form_pegar_{row['id']}", clear_on_submit=True):
                    st.markdown("**Obrigatório:** Informe o número da O.S. interna da Assistência para iniciar o serviço.")
                    os_manutencao = st.text_input("Nº da O.S. de Manutenção:")
                    
                    submit = st.form_submit_button("🛠️ Iniciar Manutenção", type="primary")
                
                # Processa fora do form para evitar erro de session_state
                if submit:
                    # Trava de segurança: se o texto estiver vazio, ele não deixa salvar
                    if not os_manutencao.strip():
                        st.error("❌ Você precisa digitar a O.S. para pegar o equipamento!")
                    else:
                        from chamados import registrar_inicio_manutencao
                        registrar_inicio_manutencao(row['id'], st.session_state.usuario, os_manutencao)
                        st.success("✅ Equipamento movido para a sua bancada!")
                        st.rerun()
    else:
        st.success("🎉 Fila vazia! Nenhum equipamento aguardando triagem.")