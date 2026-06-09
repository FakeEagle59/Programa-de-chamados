import streamlit as st
import pandas as pd
from datetime import date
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

                    decisao = st.radio(
                        "Decisão de Auditoria:",
                        ["Nenhuma", "Sim (Fechar Chamado)", "Não (Solicitar Peça)"],
                        index=0
                    )

                    id_pedido_sc = None
                    data_pedido = None
                    if decisao == "Não (Solicitar Peça)":
                        id_pedido_sc = st.text_input("ID do Pedido (SC)")
                        data_pedido = st.date_input("Data do Pedido", value=date.today())
                    
                    submit_atualizacao = st.form_submit_button("💾 Salvar Atualização", type="primary")
                
                # Processa fora do form para evitar erro de session_state
                if submit_atualizacao:
                    if not novo_relato.strip():
                        st.warning("⚠️ Por favor, escreva um relato do que foi feito.")
                    elif decisao == "Não (Solicitar Peça)" and not id_pedido_sc.strip():
                        st.warning("⚠️ Informe o ID do Pedido (SC) para solicitar a peça.")
                    else:
                        from chamados import atualizar_status_bancada
                        data_conclusao = None
                        data_solicitacao = None
                        id_pedido_compras = None
                        peca_solicitada = None

                        if decisao == "Sim (Fechar Chamado)":
                            data_conclusao = date.today().isoformat()
                            novo_status = "Pronto para Devolução (Suporte)"
                            peca_solicitada = "Não"

                        if decisao == "Não (Solicitar Peça)":
                            data_solicitacao = data_pedido.isoformat()
                            id_pedido_compras = id_pedido_sc.strip()
                            peca_solicitada = "Sim"
                            novo_status = "Aguardando Estoque"

                        atualizar_status_bancada(
                            row['id'],
                            st.session_state.usuario,
                            novo_status,
                            novo_relato,
                            id_pedido_compras=id_pedido_compras,
                            data_solicitacao=data_solicitacao,
                            data_conclusao=data_conclusao,
                            peca_solicitada=peca_solicitada
                        )
                        st.success("✅ Chamado atualizado!")
                        st.rerun()

                if row['status_global'] == "Aguardando Estoque":
                    if st.button("A Peça Chegou", key=f"botao_chegou_{row['id']}"):
                        from chamados import atualizar_status_bancada
                        atualizar_status_bancada(
                            row['id'],
                            st.session_state.usuario,
                            "Na Bancada (Assistência)",
                            "Peça liberada pelo estoque e retornando à bancada.",
                            data_liberacao_estoque=date.today().isoformat(),
                            peca_solicitada="Sim"
                        )
                        st.success("✅ Data de liberação do estoque registrada.")
                        st.rerun()
    else:
        st.success("Sua bancada está limpa! Nenhum equipamento em manutenção no momento.")