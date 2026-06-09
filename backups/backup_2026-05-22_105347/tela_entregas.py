import streamlit as st
import pandas as pd
from datetime import date
from database import get_db_chamados
from config import CORES

def tela_entregas():
    st.title("📤 Entregas Pendentes (Baixa Final)")
    st.info("Equipamentos prontos na Assistência que aguardam devolução pelo Suporte.")
    
    with get_db_chamados() as conn:
        # Busca apenas o que está pronto para devolução
        query = "SELECT * FROM retiradas WHERE status_global = 'Pronto para Devolução (Suporte)' ORDER BY id ASC"
        df = pd.read_sql_query(query, conn)
    
    if not df.empty:
        for item in df.itertuples():
            # Card estilizado
            st.markdown(f"""
            <div style="border:1px solid {CORES['borda_card']}; border-radius:12px; padding:15px; background-color:{CORES['fundo_container']}; margin-bottom:10px; border-left: 5px solid {CORES['status_pronto']};">
                <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid {CORES['borda_container']}; padding-bottom:8px; margin-bottom:10px;">
                    <div>
                        <b style="color:{CORES['cor_primaria']}; font-size:16px;">OS Retirada {item.os_retirada}</b>
                        <span style="color:{CORES['placeholder']}; font-size:13px; margin-left:10px;">| {item.equipamento}</span>
                    </div>
                    <span style='background:{CORES['status_pronto']}; color:white; padding:4px 12px; border-radius:20px; font-size:11px; font-weight:bold;'>✅ PRONTO</span>
                </div>
                <div style="font-size:13px; color:{CORES['texto_input']};">
                    📍 <b>Unidade:</b> {item.unidade} | 🏢 <b>Setor:</b> {item.setor}
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Formulário de Baixa
            with st.form(key=f"form_baixa_{item.id}"):
                col1, col2, col3 = st.columns([2, 2, 1])
                
                os_e = col1.text_input("Nº O.S. de Entrega:")
                dt_e = col2.date_input("Data da Entrega:", date.today())
                tec_e = col3.text_input("Técnico", value=st.session_state.usuario, disabled=True)
                
                submit = st.form_submit_button("🏁 Dar Baixa", use_container_width=True, type="primary")
            
            # Processa fora do form
            if submit:
                if not os_e.strip():
                    st.error("⚠️ Informe a O.S. de Entrega!")
                else:
                    from chamados import finalizar_chamado
                    # Passando o ID, o usuário logado, a O.S. e a Data
                    finalizar_chamado(item.id, st.session_state.usuario, os_e, dt_e)
                    st.success("✅ Chamado finalizado com sucesso!")
                    st.rerun()
                        
    else:
        st.success("🎉 Tudo entregue! Nenhuma pendência no momento.")