import streamlit as st
from usuarios import (
    obter_nomes_usuarios, adicionar_usuario, 
    admin_editar_usuario, deletar_usuario
)
from database import get_db_usuarios
import pandas as pd
from config import PERFIS, SENHA_DEFAULT_NOVO_USUARIO

# ==========================================
# TELA: ADMINISTRAÇÃO DE USUÁRIOS
# ==========================================
def tela_admin():
    st.title("⚙️ Gerenciamento de Equipe")
    
    # Abas: Adicionar, Editar, Remover
    tab_add, tab_edit, tab_del = st.tabs(["➕ Novo Técnico", "✏️ Editar / Resetar", "🗑️ Remover"])
    
    # --- TAB: ADICIONAR ---
    with tab_add:
        with st.form("form_add_usuario", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            
            n_nome = c1.text_input("Nome do Técnico (Login)")
            n_senha = c2.text_input("Senha Inicial", value=SENHA_DEFAULT_NOVO_USUARIO)
            n_perfil = c3.selectbox("Perfil", PERFIS)
            
            if st.form_submit_button("Criar Usuário", type="primary"):
                if adicionar_usuario(n_nome, n_senha, n_perfil):
                    st.success("Cadastrado com sucesso!")
                    st.rerun()
                else:
                    st.error("⚠️ Já existe um usuário com este nome.")

    # --- TAB: EDITAR ---
    with tab_edit:
        with st.form("form_edit_usuario", clear_on_submit=False):
            usr_sel = st.selectbox("Selecione o técnico:", [""] + obter_nomes_usuarios())
            
            c_ed1, c_ed2 = st.columns(2)
            n_novo_nome = c_ed1.text_input("Corrigir Nome")
            n_novo_perfil = c_ed2.selectbox("Novo Perfil", PERFIS)
            
            n_nova_senha = st.text_input("Nova Senha (Deixe vazio para não alterar)")
            
            if st.form_submit_button("Salvar Modificações"):
                if usr_sel and n_novo_nome:
                    admin_editar_usuario(usr_sel, n_novo_nome, n_nova_senha, n_novo_perfil)
                    st.success("Atualizado!")
                    st.rerun()

    # --- TAB: DELETAR ---
    with tab_del:
        with st.form("form_deletar_usuario", clear_on_submit=True):
            # Não permitir deletar Admin
            usuarios_sem_admin = [u for u in obter_nomes_usuarios() if u != "Admin"]
            usr_del = st.selectbox("Remover usuário:", [""] + usuarios_sem_admin)
            
            if st.form_submit_button("Excluir Usuário", type="primary"):
                if usr_del:
                    deletar_usuario(usr_del)
                    # Remove sessões do usuário deletado
                    with get_db_usuarios() as conn:
                        conn.cursor().execute("DELETE FROM sessoes WHERE nome_usuario = ?", (usr_del,))
                        conn.commit()
                    st.success("Deletado.")
                    st.rerun()

    st.divider()
    
    # Lista de usuários cadastrados
    st.subheader("👥 Equipe Cadastrada")
    with get_db_usuarios() as conn:
        df_users = pd.read_sql_query(
            "SELECT nome as 'Nome / Login', perfil as 'Perfil', precisa_mudar_senha FROM usuarios", 
            conn
        )
        df_users['precisa_mudar_senha'] = df_users['precisa_mudar_senha'].apply(
            lambda x: "Pendente" if x == 1 else "Ok"
        )
    
    st.dataframe(df_users, hide_index=True, use_container_width=True)