import streamlit as st
from usuarios import validar_login, verificar_sessao, encerrar_sessao, validar_e_atualizar_sessao, obter_perfil_usuario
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
    # Barra Lateral (Menu Customizado por Perfil)
    st.sidebar.markdown(f"### 👤 {st.session_state.usuario}")
    st.sidebar.markdown(f"**Nível:** {st.session_state.perfil}")
    st.sidebar.divider()

    # Definição do Menu
    opcoes_menu = ["📊 Monitor de Status", "🏢 Unidades (Por Setor)"]

    if st.session_state.perfil in ["Assistência", "Admin"]:
        opcoes_menu.extend(["⏳ Fila de Espera", "🛠️ Minha Bancada"])

    if st.session_state.perfil in ["Suporte", "Admin"]:
        opcoes_menu.extend(["📥 Registrar Retirada", "📤 Entregas Pendentes"])

    if st.session_state.perfil == "Admin":
        opcoes_menu.append("⚙️ Gestão de Usuários")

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

# Estilização CSS Final
st.markdown(f"""
    <style>
        .stButton>button {{ border-radius: 8px; }}
        [data-testid="stSidebar"] {{ background-color: {CORES['sidebar']}; }}
    </style>
""", unsafe_allow_html=True)