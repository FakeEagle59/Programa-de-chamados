import streamlit as st

from usuarios import validar_login, verificar_sessao, encerrar_sessao, validar_e_atualizar_sessao, obter_perfil_usuario, atualizar_senha_obrigatoria

from config import CORES

import database  # Apenas importar já executa a criação das tabelas



# Importação de todas as telas modulares

from tela_status import tela_status

from tela_unidades import tela_unidades

from tela_fila import tela_fila

from tela_bancada import tela_bancada

from tela_entregas import tela_entregas

from tela_suporte import tela_suporte

from tela_admin import tela_admin

from tela_relatorios import tela_relatorios

from tela_visualizacao import tela_visualizacao
 
from tela_edicao_retiradas import tela_edicao_retiradas



# Configuração da Página

st.set_page_config(

    page_title="Gestão de Equipamentos",

    page_icon="🛠️",

    layout="wide",

    initial_sidebar_state="expanded"

)



# --- GERENCIAMENTO DE SESSÃO (Persistência) ---

if 'autenticado' not in st.session_state:

    st.session_state.autenticado = False



# Verifica token na URL para persistência após refresh (F5)

token_url = st.query_params.get("token")

if token_url and not st.session_state.autenticado:

    nome = validar_e_atualizar_sessao(token_url)

    if nome and nome != "EXPIRADO":

        st.session_state.autenticado = True

        st.session_state.usuario = nome

        st.session_state.perfil = obter_perfil_usuario(nome)

        st.session_state.token = token_url

    else:

        st.query_params.clear()



# --- TELA DE LOGIN ---

if not st.session_state.autenticado:

    st.markdown(f"<h1 style='text-align: center; color: {CORES['cor_primaria']};'>🔐 Acesso ao Sistema</h1>", unsafe_allow_html=True)

    

    with st.container():

        _, col_c, _ = st.columns([1, 2, 1])

        with col_c:

            with st.form("login_form"):

                user = st.text_input("Usuário")

                pw = st.text_input("Senha", type="password")

                if st.form_submit_button("Entrar", use_container_width=True):

                    if validar_login(user, pw):

                        st.query_params["token"] = st.session_state.token

                        st.success("Login realizado com sucesso!")

                        st.rerun()

                    else:

                        st.error("Usuário ou senha incorretos.")



# --- SISTEMA LOGADO ---

else:

    # Se o usuário precisa trocar a senha no primeiro acesso, bloqueia o sistema
    if st.session_state.get('precisa_mudar_senha', 0) == 1:
        st.warning("Você precisa alterar sua senha no primeiro acesso.")
        with st.container():
            _, col_c, _ = st.columns([1, 2, 1])
            with col_c:
                with st.form("troca_senha_form"):
                    nova_senha = st.text_input("Nova Senha", type="password")
                    confirma_senha = st.text_input("Confirmar Nova Senha", type="password")
                    if st.form_submit_button("Salvar nova senha", use_container_width=True):
                        if len(nova_senha or "") < 4:
                            st.error("A senha deve ter ao menos 4 caracteres.")
                        elif (nova_senha or "") != (confirma_senha or ""):
                            st.error("As senhas não coincidem.")
                        else:
                            nome_usuario = st.session_state.get('usuario')
                            if not nome_usuario:
                                st.error("Usuário não identificado. Faça login novamente.")
                            else:
                                ok = atualizar_senha_obrigatoria(nome_usuario, nova_senha)
                                if ok:
                                    st.success("Senha atualizada com sucesso.")
                                    st.session_state.precisa_mudar_senha = 0
                                    st.rerun()
                                else:
                                    st.error("Falha ao atualizar a senha. Tente novamente.")
        st.stop()

    # Barra Lateral (Menu Customizado por Perfil)

    st.sidebar.markdown(f"### 👤 {st.session_state.usuario}")

    st.sidebar.markdown(f"**Nível:** {st.session_state.perfil}")

    st.sidebar.divider()



    # Definição do Menu

    if st.session_state.perfil == "Visualizador":

        opcoes_menu = ["👀 Painel de Visualização"]

    else:

        opcoes_menu = ["📊 Monitor de Status", "🏢 Unidades (Por Setor)"]



    if st.session_state.perfil in ["Assistência", "Admin"]:

        opcoes_menu.extend(["⏳ Fila de Espera", "🛠️ Minha Bancada"])



    if st.session_state.perfil in ["Admin", "Assistência"]:

        opcoes_menu.append("📈 Relatórios")



    if st.session_state.perfil in ["Suporte", "Admin"]:

        opcoes_menu.extend(["📥 Registrar Retirada", "📤 Entregas Pendentes"])



    if st.session_state.perfil == "Admin":
        opcoes_menu.append("⚙️ Gestão de Usuários")
        opcoes_menu.append("✏️ Edição de Retiradas")



    escolha = st.sidebar.radio("Navegação:", opcoes_menu)

    

    st.sidebar.divider()

    if st.sidebar.button("🚪 Sair do Sistema", use_container_width=True):

        encerrar_sessao()

        st.query_params.clear()

        st.rerun()



    # ROTEAMENTO DE TELAS

    if escolha == "📊 Monitor de Status":

        tela_status()

    elif escolha == "🏢 Unidades (Por Setor)":

        tela_unidades()

    elif escolha == "⏳ Fila de Espera":

        tela_fila()

    elif escolha == "🛠️ Minha Bancada":

        tela_bancada()

    elif escolha == "📥 Registrar Retirada":

        tela_suporte()

    elif escolha == "📤 Entregas Pendentes":

        tela_entregas()

    elif escolha == "⚙️ Gestão de Usuários":

        tela_admin()
    elif escolha == "✏️ Edição de Retiradas":

        tela_edicao_retiradas()

    elif escolha == "📈 Relatórios":

        tela_relatorios()

    elif escolha == "👀 Painel de Visualização":

        tela_visualizacao()



# Estilização CSS Final

st.markdown(f"""

    <style>

        .stButton>button {{ border-radius: 8px; }}

        [data-testid="stSidebar"] {{ background-color: {CORES['sidebar']}; }}

    </style>

""", unsafe_allow_html=True)



st.markdown(

    "<div style='margin-top:24px; padding:18px 24px; text-align:center; background:#0b1220; border:1px solid #238636; border-radius:14px; color:#c9d1d9; font-size:14px; font-weight:600;'>" \

    "Desenvolvido por <strong><span style='color:#58a6ff;'>Yuri Girão da Costa</span></strong> • © 2026 " \

    "• Gestão de Equipamentos com visualização em tempo real e relatórios exportáveis.</div>",

    unsafe_allow_html=True

)