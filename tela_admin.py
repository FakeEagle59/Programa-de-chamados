import streamlit as st
from usuarios import (
    obter_nomes_usuarios, adicionar_usuario, 
    admin_editar_usuario, deletar_usuario, obter_todos_usuarios
)
from database import get_db_usuarios, get_db_chamados
from chamados import (
    obter_todas_retiradas, atualizar_retirada_admin
)
import pandas as pd
from config import PERFIS, SENHA_DEFAULT_NOVO_USUARIO


def _flatten_multiindex_columns(columns):
    flattened = []
    for col in columns:
        if isinstance(col, tuple):
            first = str(col[0] or "").strip()
            second = str(col[1] or "").strip()
            if second and "unnamed" not in second.lower():
                flattened.append(second)
            else:
                flattened.append(first)
        else:
            flattened.append(str(col or "").strip())
    return flattened


def _read_import_dataframe(uploaded_file):
    file_name = uploaded_file.name.lower()
    if file_name.endswith(".csv"):
        return pd.read_csv(uploaded_file)

    # The official XLSM import template has the actual headers in rows 2 and 3,
    # with data starting after a couple of extra helper rows.
    if file_name.endswith(".xlsm"):
        df = pd.read_excel(uploaded_file, header=[1, 2], skiprows=[3, 4], engine="openpyxl")
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = _flatten_multiindex_columns(df.columns)

        if len(df.columns) >= 28 and "UNIDADE" in df.columns and "STATUS" in df.columns:
            df = df.iloc[:, [0, 1, 2, 3, 5, 6, 7, 25, 26, 27]].copy()
            df.columns = [
                'unidade', 'setor', 'equipamento', 'empresa',
                'tecnico_suporte', 'os_retirada', 'data_chamado',
                'os_entrega', 'data_entrega', 'status_global'
            ]
            return df

        return df

    return pd.read_excel(uploaded_file, engine="openpyxl")


# ==========================================
# TELA: ADMINISTRAÇÃO DE USUÁRIOS
# ==========================================
def tela_admin():
    st.title("⚙️ Gerenciamento de Equipe")
    
    # Abas: Adicionar, Importar, Dashboard
    tab_add, tab_import, tab_dashboard = st.tabs([
        "➕ Novo Técnico",
        "📥 Importar Chamados",
        "👥 Dashboard de Usuários"
    ])
    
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
    
    # --- TAB: IMPORTAR ---
    with tab_import:
        st.subheader("Importar Planilha de Chamados")
        st.markdown(
            "Faça upload de um arquivo CSV, XLSX ou XLSM contendo os campos: Unidade, Setor, Equipamento, Empresa, Técnico, O.S, Data Retirada, O.S de Entrega, Data Entrega, Status."
        )
        uploaded_file = st.file_uploader(
            "Selecione o arquivo de importação",
            type=["csv", "xls", "xlsx", "xlsm"],
            help="O nome das colunas pode variar em maiúsculas/minúsculas."
        )

        if uploaded_file is not None:
            try:
                df_import = _read_import_dataframe(uploaded_file)
            except Exception as e:
                st.error(f"❌ Falha ao ler o arquivo: {e}")
                df_import = pd.DataFrame()

            if not df_import.empty:
                df_preview = df_import.head(10)
                st.write("Pré-visualização dos dados importados:")
                st.dataframe(df_preview, use_container_width=True)

                if st.button("📥 Importar registros", type="primary"):
                    columns_map = {
                        'unidade': 'unidade',
                        'setor': 'setor',
                        'equipamento': 'equipamento',
                        'empresa': 'empresa',
                        'técnico': 'tecnico_suporte',
                        'tecnico': 'tecnico_suporte',
                        'tecnico responsavel': 'tecnico_suporte',
                        'os de retirada': 'os_retirada',
                        'os retirada': 'os_retirada',
                        'os': 'os_retirada',
                        'ordem de serviço': 'os_retirada',
                        'ordem de servico': 'os_retirada',
                        'os_retirada': 'os_retirada',
                        'data de abertura': 'data_chamado',
                        'data abertura': 'data_chamado',
                        'data_retirada': 'data_chamado',
                        'data_chamado': 'data_chamado',
                        'os de devolução': 'os_entrega',
                        'os de devolucao': 'os_entrega',
                        'os_devolucao': 'os_entrega',
                        'os_entrega': 'os_entrega',
                        'data de devolução': 'data_entrega',
                        'data de devolucao': 'data_entrega',
                        'data_entrega': 'data_entrega',
                        'devolução para unidade': 'os_entrega',
                        'devolucao para unidade': 'os_entrega',
                        'status': 'status_global',
                        'status_global': 'status_global'
                    }

                    import_columns = {}
                    for col in df_import.columns:
                        key = str(col).strip().lower()
                        if key in columns_map:
                            import_columns[columns_map[key]] = col

                    required_columns = ['unidade', 'setor', 'equipamento', 'empresa', 'tecnico_suporte', 'os_retirada', 'data_chamado', 'status_global']
                    missing = [col for col in required_columns if col not in import_columns]

                    if missing:
                        st.error(
                            f"❌ Colunas obrigatórias ausentes: {', '.join(missing)}."
                        )
                    else:
                        db_columns = [
                            'os_retirada', 'data_chamado', 'unidade', 'setor', 'equipamento', 'empresa',
                            'tecnico_suporte', 'status_global', 'os_manutencao', 'data_manutencao',
                            'relato_assistencia', 'sub_status_assist', 'data_conclusao', 'peca_solicitada',
                            'data_solicitacao', 'os_entrega', 'data_entrega', 'tecnico_entrega', 'defeito_relatado'
                        ]

                        rename_map = {orig: target for target, orig in import_columns.items()}
                        df_to_import = df_import.rename(columns=rename_map)

                        for col in db_columns:
                            if col not in df_to_import.columns:
                                df_to_import[col] = None

                        df_to_import = df_to_import[db_columns].copy()

                        for col in ['unidade', 'setor', 'equipamento', 'empresa', 'tecnico_suporte']:
                            df_to_import[col] = df_to_import[col].astype(str).fillna('').str.strip().str.upper()

                        df_to_import['os_retirada'] = df_to_import['os_retirada'].astype(str).fillna('').str.strip()
                        df_to_import['status_global'] = df_to_import['status_global'].astype(str).fillna('').str.strip()
                        df_to_import['data_chamado'] = pd.to_datetime(df_to_import['data_chamado'], errors='coerce').dt.strftime('%Y-%m-%d')
                        df_to_import['data_entrega'] = pd.to_datetime(df_to_import['data_entrega'], errors='coerce').dt.strftime('%Y-%m-%d')

                        df_to_import = df_to_import[df_to_import['os_retirada'] != ''].copy()
                        df_to_import = df_to_import.drop_duplicates(subset=['os_retirada'])

                        with get_db_chamados() as conn:
                            existing = pd.read_sql_query('SELECT os_retirada FROM retiradas', conn)
                            existing_os = set(existing['os_retirada'].astype(str).str.strip().tolist())
                            df_to_import = df_to_import[~df_to_import['os_retirada'].isin(existing_os)].copy()

                            total_new = len(df_to_import)
                            if total_new > 0:
                                df_to_import.to_sql('retiradas', conn, if_exists='append', index=False)

                        st.success(
                            f"✅ Importação concluída: {total_new} registros importados, {len(df_import) - total_new} registros ignorados por duplicidade ou falta de O.S.."
                        )
                        st.info("A tabela de retiradas do sistema foi atualizada com os novos dados sem apagar registros existentes.")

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
            
            st.divider()
            
            st.subheader("📝 Editar Retiradas")
            df_retiradas = obter_todas_retiradas()

            if df_retiradas.empty:
                st.info("Nenhuma retirada cadastrada no sistema.")
            else:
                df_retiradas['display'] = df_retiradas.apply(
                    lambda row: f"OS {row['os_retirada']} - {row['unidade']} / {row['equipamento']}",
                    axis=1
                )

                retirada_selecionada = st.selectbox(
                    "Selecione a retirada para editar:",
                    [""] + df_retiradas['display'].tolist(),
                    key="select_retirada_edit"
                )

                if retirada_selecionada:
                    selected_id = int(df_retiradas[df_retiradas['display'] == retirada_selecionada]['id'].iloc[0])
                    retirada = df_retiradas[df_retiradas['id'] == selected_id].iloc[0]

                    with st.form("form_edit_retirada"):
                        status_atual = st.text_input(
                            "Status Global",
                            value=retirada['status_global'] or '',
                            key="edit_status_retirada"
                        )
                        os_entrega = st.text_input(
                            "O.S. de Entrega",
                            value=retirada.get('os_entrega', '') or '',
                            key="edit_os_entrega"
                        )
                        data_entrega = st.text_input(
                            "Data de Entrega",
                            value=retirada.get('data_entrega', '') or '',
                            key="edit_data_entrega"
                        )
                        tecnico_entrega = st.text_input(
                            "Técnico de Entrega",
                            value=retirada.get('tecnico_entrega', '') or '',
                            key="edit_tecnico_entrega"
                        )
                        relato_assistencia = st.text_area(
                            "Relato de Assistência",
                            value=retirada.get('relato_assistencia', '') or '',
                            key="edit_relato_assistencia",
                            height=180
                        )

                        if st.form_submit_button("💾 Salvar Alterações na Retirada"):
                            atualizar_retirada_admin(
                                selected_id,
                                status_atual.strip() or retirada['status_global'],
                                relato_assistencia.strip(),
                                os_entrega.strip(),
                                data_entrega.strip(),
                                tecnico_entrega.strip() or retirada.get('tecnico_entrega', '')
                            )
                            st.success("✅ Retirada atualizada com sucesso!")
                            st.rerun()