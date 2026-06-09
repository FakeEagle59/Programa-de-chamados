import streamlit as st
import pandas as pd
from database import get_db_chamados

def tela_bancada():
    st.title("🛠️ Minha Bancada (Em Manutenção)")
    st.info("Equipamentos que você já recebeu e estão em conserto ou aguardando peça.")

    with get_db_chamados() as conn:
        # O banco de dados filtra e traz APENAS o que está na bancada ou no estoque
        df = pd.read_sql_query("SELECT * FROM retiradas WHERE status_global IN ('Na Bancada (Assistência)', 'Aguardando Estoque') ORDER BY id DESC", conn)

    if not df.empty:
        for _, row in df.iterrows():
            icone = "📦" if "Estoque" in row['status_global'] else "🛠️"
            with st.expander(f"{icone} O.S. Retirada: {row['os_retirada']} - {row['equipamento']} ({row['status_global']})"):
                
                # Mostra o histórico de tudo que já foi feito para o técnico não se perder
                st.markdown("**📋 Histórico de Relatos:**")
                st.info(row.get('relato_assistencia', 'Sem relatos ainda.'))
                
                # === FORMULÁRIO DE ATUALIZAÇÃO COM DROPDOWN ===
                with st.form(key=f"form_atualizar_{row['id']}", clear_on_submit=True):
                    opcoes_status = ["Na Bancada (Assistência)", "Aguardando Estoque", "Pronto para Devolução (Suporte)"]
                    
                    # Faz o dropdown já vir selecionado no status atual do equipamento
                    index_atual = opcoes_status.index(row['status_global']) if row['status_global'] in opcoes_status else 0
                    novo_status = st.selectbox("Mudar Status para:", opcoes_status, index=index_atual)
                    
                    novo_relato = st.text_area("Relato Técnico (O que foi feito agora?):")
                    
                    submit_atualizacao = st.form_submit_button("💾 Salvar Atualização", type="primary")
                
                # Processa fora do form para evitar erro de session_state
                if submit_atualizacao:
                    if not novo_relato.strip():
                        st.warning("⚠️ Por favor, escreva um relato do que foi feito.")
                    else:
                        from chamados import atualizar_status_bancada
                        atualizar_status_bancada(row['id'], st.session_state.usuario, novo_status, novo_relato)
                        st.success("✅ Chamado atualizado!")
                        st.rerun()
    else:
        st.success("Sua bancada está limpa! Nenhum equipamento em manutenção no momento.")