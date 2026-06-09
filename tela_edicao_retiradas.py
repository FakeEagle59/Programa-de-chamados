import streamlit as st
import pandas as pd
from database import get_db_chamados, get_db_usuarios
from chamados import admin_update_retirada, alterar_responsavel_retirada
from usuarios import obter_nomes_usuarios


def tela_edicao_retiradas():
    """Tela completa de edição de retiradas — visível apenas para Admins."""
    # Verifica permissão
    is_admin = (st.session_state.get('user_role','').lower() == 'admin') or (st.session_state.get('perfil') == 'Admin')
    if not is_admin:
        st.warning("Acesso restrito: painel de edição disponível somente para Admin.")
        return

    st.title("⚙️ Edição de Retiradas (Admin)")
    st.markdown("Use este painel para editar registros de forma irrestrita e atribuir técnicos.")

    # Carrega técnicos ativos
    with get_db_usuarios() as conn:
        df_users = pd.read_sql_query("SELECT nome, perfil FROM usuarios ORDER BY nome", conn)
    tecnicos = df_users[df_users['perfil'].isin(['Assistência','Suporte'])]['nome'].tolist() if not df_users.empty else []

    # Carrega retiradas
    with get_db_chamados() as conn:
        df = pd.read_sql_query("SELECT * FROM retiradas ORDER BY id DESC", conn)

    if df.empty:
        st.info("Nenhuma retirada cadastrada no sistema.")
        return

    df['display'] = df.apply(lambda r: f"{r.id} — OS:{r.os_retirada or ''} — {r.equipamento or ''} — {r.unidade or ''}", axis=1)
    escolha = st.selectbox("Selecione o registro para editar:", [""] + df['display'].tolist())
    if not escolha:
        return

    selected_id = int(escolha.split(' — ')[0])
    registro = df[df['id'] == selected_id].iloc[0].to_dict()

    st.subheader(f"Registro {selected_id} — Detalhes atuais")
    st.write({k: registro.get(k) for k in registro.keys() if k != 'display'})

    st.markdown("---")
    st.subheader("Atualizar Responsável pela Retirada")
    current_resp = registro.get('tecnico_suporte', '') or ''
    st.write(f"Responsável atual: **{current_resp or 'não definido'}**")

    nomes_disponiveis = obter_nomes_usuarios()
    if nomes_disponiveis:
        default_index = nomes_disponiveis.index(current_resp) + 1 if current_resp in nomes_disponiveis else 0
        novo_responsavel = st.selectbox(
            "Selecione o novo responsável pela retirada:",
            [""] + nomes_disponiveis,
            index=default_index
        )
    else:
        novo_responsavel = st.text_input(
            "Digite o novo responsável pela retirada:",
            value=current_resp
        )

    if st.button("Atualizar Responsável pela Retirada"):
        if not novo_responsavel:
            st.error("Informe o nome do novo responsável.")
        else:
            alterar_responsavel_retirada(selected_id, novo_responsavel, admin_user=st.session_state.get('usuario'))
            st.success("Responsável pela retirada atualizado com sucesso.")

    st.markdown("---")
    st.subheader("Edição Avançada (Irrestrita)")

    # Consulta colunas da tabela
    with get_db_chamados() as conn:
        c = conn.cursor()
        c.execute("PRAGMA table_info(retiradas)")
        cols_info = c.fetchall()
    cols = [c[1] for c in cols_info]

    # Carrega valores atuais para preencher
    with get_db_chamados() as conn:
        df_rec = pd.read_sql_query("SELECT * FROM retiradas WHERE id = ?", conn, params=(selected_id,))
    if df_rec.empty:
        st.error("Registro não encontrado.")
        return
    rec = df_rec.iloc[0].to_dict()

    with st.form("form_edit_full"):
        updates = {}
        required = ['os_retirada','unidade','equipamento','status_global']
        for col in cols:
            if col == 'id':
                st.write(f"{col}: {rec.get(col)}")
                continue
            val = rec.get(col, None)
            # Tipos simplificados: date fields shown as text
            new_val = st.text_input(col, value=str(val) if val is not None else "")
            updates[col] = new_val.strip() if new_val != "" else None
        submit = st.form_submit_button("Salvar alterações (Admin)")

    if submit:
        # validações simples
        for rq in required:
            if not updates.get(rq):
                st.error(f"Campo obrigatório vazio: {rq}")
                break
        else:
            payload = updates.copy()
            # remove id se presente
            payload.pop('id', None)
            ok = admin_update_retirada(selected_id, payload, admin_user=st.session_state.get('usuario'))
            if ok:
                st.success("Registro atualizado com sucesso.")
            else:
                st.error("Falha ao atualizar o registro.")
