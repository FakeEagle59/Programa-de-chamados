import streamlit as st
from datetime import date
from config import EMPRESAS
from chamados import verificar_os_existe, salvar_retirada

# ==========================================
# TELA: REGISTRAR RETIRADA (SUPORTE)
# ==========================================
def tela_suporte():
    st.title("📥 Lançar Retirada")
    
    with st.form("form_suporte", clear_on_submit=True):
        # Linha 1: OS e Data
        c1, c2 = st.columns(2)
        os_r = c1.text_input("O.S. (Chamado)")
        dt_r = c2.date_input("Data", date.today())
        
        # Linha 2: Unidade e Setor
        c3, c4 = st.columns(2)
        und = c3.text_input("Unidade")
        setor = c4.text_input("Setor")
        
        # Linha 3: Equipamento
        eqp = st.text_input("Equipamento")
        
        # Linha 4: Empresa (radio)
        emp = st.radio("Empresa", EMPRESAS, horizontal=True)
        
        # Linha 5: Defeito
        defeito = st.text_area("🚨 Defeito Relatado / Motivo da Retirada")
        
        # Linha 6: Técnico (auto-preenchido, somente leitura)
        tec = st.text_input("Técnico Responsável", value=st.session_state.usuario, disabled=True)
        
        # Botão de submit
        if st.form_submit_button("Lançar Retirada"):
            # Validação
            if os_r and und and eqp:
                # Verifica se OS já existe
                if verificar_os_existe(os_r):
                    st.error("⚠️ A O.S. já está registrada no sistema! Verifique o número.")
                else:
                    # Salva a retirada
                    salvar_retirada(os_r, dt_r, und, setor, eqp, emp, defeito, tec)
                    st.success("Enviado para a fila da Assistência!")
            else:
                st.error("Preencha O.S., Unidade e Equipamento.")