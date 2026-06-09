import streamlit as st
from usuarios import (
    obter_nomes_usuarios, adicionar_usuario, 
    admin_editar_usuario, deletar_usuario, obter_todos_usuarios
)
from database import get_db_usuarios
import pandas as pd
from config import PERFIS, SENHA_DEFAULT_NOVO_USUARIO

# ==========================================
# TELA: ADMINISTRAÇÃO DE USUÁRIOS
# ==========================================
def tela_admin():
    st.title("⚙️ Gerenciamento de Equipe")
    
    # Abas: Adicionar, Dashboard
    tab_add, tab_dashboard = st.tabs(["➕ Novo Técnico", "👥 Dashboard de Usuários"])
    
    # --- TAB: ADICIONAR ---
    with tab_add:
        st.subheader("Cadastrar Novo Técnico")
        
        with st.form("form_add_usuario", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            
            n_nome = c1.text_input("Nome do Técnico (Login) *", placeholder="Ex: João Silva")
            n_senha = c2.text_input("Senha Inicial *", value=SENHA_DEFAULT_NOVO_USUARIO)
            n_perfil = c3.selectbox("Perfil *", PERFIS)
            
            if st.form_submit_button("Criar Usuário", type="primary"):
                # Validação de campos obrigatórios
                if not n_nome or not n_nome.strip():
                    st.error("❌ O nome do técnico é obrigatório!")
                elif not n_senha or not n_senha.strip():
                    st.error("❌ A senha é obrigatória!")
                elif not n_perfil:
                    st.error("❌ O perfil é obrigatório!")
                else:
                    if adicionar_usuario(n_nome.strip(), n_senha, n_perfil):
                        st.success("✅ Usuário cadastrado com sucesso!")
                        st.rerun()
                    else:
                        st.error("⚠️ Já existe um usuário com este nome!")
    
    # --- TAB: DASHBOARD ---
    with tab_dashboard:
        st.subheader("Gerenciar Usuários Cadastrados")
        
        # Obter todos os usuários
        df_users = obter_todos_usuarios()
        
        if df_users.empty:
            st.info("Nenhum usuário cadastrado.")
        else:
            # Adicionar coluna de ações
            st.dataframe(
                df_users.rename(columns={
                    'nome': 'Nome / Login',
                    'perfil': 'Perfil',
                    'precisa_mudar_senha': 'Status'
                }).assign(**{
                    'Status': df_users['precisa_mudar_senha'].apply(
                        lambda x: "🔄 Pendente" if x == 1 else "✅ Ok"
                    )
                }),
                hide_index=True,
                use_container_width=True
            )
            
            st.divider()
            
            # Seção de Edição
            st.subheader("✏️ Editar Técnico")
            col_edit1, col_edit2 = st.columns(2)
            
            with col_edit1:
                usuario_editar = st.selectbox(
                    "Selecione o técnico para editar:",
                    [""] + df_users['nome'].tolist(),
                    key="select_edit"
                )
            
            if usuario_editar:
                # Obter dados atuais do usuário
                usuario_atual = df_users[df_users['nome'] == usuario_editar].iloc[0]
                
                with st.form("form_edit_usuario"):
                    col_ed1, col_ed2 = st.columns(2)
                    
                    novo_nome = col_ed1.text_input(
                        "Novo Nome",
                        value=usuario_atual['nome'],
                        key="edit_nome"
                    )
                    
                    novo_perfil = col_ed2.selectbox(
                        "Novo Perfil",
                        PERFIS,
                        index=PERFIS.index(usuario_atual['perfil']) if usuario_atual['perfil'] in PERFIS else 0,
                        key="edit_perfil"
                    )
                    
                    nova_senha = st.text_input(
                        "Nova Senha (deixe vazio para manter)",
                        type="password",
                        key="edit_senha"
                    )
                    
                    if st.form_submit_button("💾 Salvar Modificações"):
                        if not novo_nome or not novo_nome.strip():
                            st.error("❌ O nome é obrigatório!")
                        else:
                            admin_editar_usuario(
                                usuario_editar,
                                novo_nome.strip(),
                                nova_senha,
                                novo_perfil
                            )
                            st.success("✅ Técnico atualizado com sucesso!")
                            st.rerun()
            
            st.divider()
            
            # Seção de Exclusão
            st.subheader("🗑️ Remover Técnico")
            col_del1, col_del2 = st.columns(2)
            
            # Não permitir deletar Admin
            usuarios_sem_admin = [u for u in df_users['nome'].tolist() if u != "Admin"]
            
            with col_del1:
                usuario_deletar = st.selectbox(
                    "Selecione o técnico para remover:",
                    [""] + usuarios_sem_admin,
                    key="select_delete"
                )
            
            if usuario_deletar:
                with col_del2:
                    st.warning(f"⚠️ Você está prestes a remover: **{usuario_deletar}**")
                    
                    if st.button("🗑️ Confirmar Exclusão", key="btn_delete", type="secondary"):
                        deletar_usuario(usuario_deletar)
                        # Remove sessões do usuário deletado
                        with get_db_usuarios() as conn:
                            conn.cursor().execute("DELETE FROM sessoes WHERE nome_usuario = ?", (usuario_deletar,))
                            conn.commit()
                        st.success(f"✅ Técnico **{usuario_deletar}** removido com sucesso!")
                        st.rerun()