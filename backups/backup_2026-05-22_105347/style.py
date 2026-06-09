import streamlit as st
from config import CORES, TITULO_SISTEMA, ICONE_PAGINA

# ==========================================
# ESTILO VISUAL DO APLICATIVO
# ==========================================
def aplicar_estilo():
    """Aplica o CSS customizado para estilização do app"""
    
    c = CORES  # Abreviação para facilitar
    
    css = f"""
    <style>
    /* Tema escuro suave */
    .stApp {{
        background-color: {c['fundo_principal']};
    }}
    
    /* Containers com borda colorida */
    .stContainer {{
        border: 1px solid {c['borda_container']};
        border-radius: 10px;
        padding: 15px;
        background-color: {c['fundo_container']};
    }}
    
    /* Cards de chamados */
    div[data-testid="stExpander"] {{
        background-color: {c['fundo_container']};
        border: 1px solid {c['borda_card']};
        border-radius: 8px;
        margin-bottom: 10px;
    }}
    
    /* Botões primários */
    button[data-testid="primary"] {{
        background: linear-gradient(90deg, {c['verde_botao']}, {c['verde_botao_hover']});
        border: none;
        border-radius: 6px;
    }}
    
    /* Headers */
    h1, h2, h3 {{
        color: {c['cor_primaria']} !important;
    }}
    
    /* ========== CAMPOS DE INPUT ========== */
    
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > div[data-baseweb="select"] {{
        background-color: {c['fundo_input']} !important;
        border: 2px solid {c['borda_input']} !important;
        color: {c['texto_input']} !important;
        border-radius: 8px !important;
    }}
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus,
    .stSelectbox > div > div > div[data-baseweb="select"]:focus-within {{
        border-color: {c['cor_primaria']} !important;
        box-shadow: 0 0 0 3px rgba(88, 166, 255, 0.3) !important;
    }}
    
    .stTextInput label, .stSelectbox label, .stDateInput label, .stTextArea label, .stRadio label {{
        color: {c['texto_input']} !important;
        font-weight: 600 !important;
        font-size: 14px !important;
    }}
    
    .stTextInput > div > div > input::placeholder,
    .stTextArea > div > div > textarea::placeholder {{
        color: {c['placeholder']} !important;
        opacity: 1 !important;
    }}
    
    .stDateInput > div > div > div {{
        background-color: {c['fundo_input']} !important;
        border: 2px solid {c['borda_input']} !important;
        border-radius: 8px !important;
    }}
    
    .stRadio > div {{
        background-color: {c['fundo_input']};
        padding: 10px;
        border-radius: 8px;
        border: 1px solid {c['borda_input']};
    }}
    
    /* ========== FIM CAMPOS ========== */
    
    /* Sidebar */
    [data-testid="stSidebar"] {{
        background-color: {c['sidebar']};
        border-right: 1px solid {c['borda_card']};
    }}
    
    /* Status badges */
    .status-badge {{
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: bold;
    }}
    
    /* Info boxes */
    div[data-testid="stInfo"] {{
        background-color: #1f6feb20;
        border-left: 4px solid #1f6feb;
    }}
    
    /* Warning boxes */
    div[data-testid="stWarning"] {{
        background-color: #d2992220;
        border-left: 4px solid #d29922;
    }}
    
    /* Success boxes */
    div[data-testid="stSuccess"] {{
        background-color: #23863620;
        border-left: 4px solid #238636;
    }}
    
    /* Error boxes */
    div[data-testid="stError"] {{
        background-color: #f8514920;
        border-left: 4px solid #f85149;
    }}
    </style>
    """
    
    st.markdown(css, unsafe_allow_html=True)

def get_titulo_pagina():
    """Retorna o título e ícone configurados"""
    return TITULO_SISTEMA, ICONE_PAGINA