import uuid
from datetime import datetime
import sqlite3
import pandas as pd
import streamlit as st
from database import get_db_usuarios
from config import TEMPO_EXPIRACAO_SESSAO

# ==========================================
# GERENCIAMENTO DE SESSÕES
# ==========================================
def criar_sessao_db(nome_usuario):
    """Cria uma nova sessão para o usuário e retorna o token"""
    token = str(uuid.uuid4())
    agora_str = datetime.now().isoformat()
    
    with get_db_usuarios() as conn:
        c = conn.cursor()
        # Remove sessões anteriores do mesmo usuário
        c.execute("DELETE FROM sessoes WHERE nome_usuario = ?", (nome_usuario,))
        c.execute(
            "INSERT INTO sessoes (token, nome_usuario, ultima_atividade) VALUES (?, ?, ?)",
            (token, nome_usuario, agora_str)
        )
        conn.commit()
    
    return token

def validar_e_atualizar_sessao(token):
    """Valida se a sessão é válida e atualiza o tempo de atividade"""
    agora = datetime.now()
    
    with get_db_usuarios() as conn:
        c = conn.cursor()
        c.execute(
            "SELECT nome_usuario, ultima_atividade FROM sessoes WHERE token = ?",
            (token,)
        )
        res = c.fetchone()
        
        if res:
            nome_usuario, ult_atv_str = res
            # Verifica se não expirou
            if (agora - datetime.fromisoformat(ult_atv_str)).total_seconds() <= TEMPO_EXPIRACAO_SESSAO:
                # Atualiza última atividade
                c.execute(
                    "UPDATE sessoes SET ultima_atividade = ? WHERE token = ?",
                    (agora.isoformat(), token)
                )
                conn.commit()
                return nome_usuario
            else:
                # Sessão expirou, remove do banco
                c.execute("DELETE FROM sessoes WHERE token = ?", (token,))
                conn.commit()
                return "EXPIRADO"
    
    return None

def apagar_sessao_db(token):
    """Remove uma sessão do banco de dados"""
    with get_db_usuarios() as conn:
        conn.cursor().execute("DELETE FROM sessoes WHERE token = ?", (token,))
        conn.commit()

# ==========================================
# GERENCIAMENTO DE USUÁRIOS
# ==========================================
def obter_nomes_usuarios():
    """Retorna lista de todos os nomes de usuários"""
    with get_db_usuarios() as conn:
        df = pd.read_sql_query("SELECT nome FROM usuarios ORDER BY nome", conn)
        return df['nome'].tolist()

def autenticar_usuario(nome, senha):
    """Retorna (perfil, precisa_mudar_senha) se login for válido, None caso contrário"""
    with get_db_usuarios() as conn:
        c = conn.cursor()
        c.execute(
            "SELECT perfil, precisa_mudar_senha FROM usuarios WHERE nome=? AND senha=?",
            (nome, senha)
        )
        return c.fetchone()

def atualizar_senha_usuario_pessoal(nome, nova_senha):
    """Atualiza a senha de um usuário e remove a flag de mudança obrigatória"""
    with get_db_usuarios() as conn:
        conn.cursor().execute(
            "UPDATE usuarios SET senha = ?, precisa_mudar_senha = 0 WHERE nome = ?",
            (nova_senha, nome)
        )
        conn.commit()


def atualizar_senha_obrigatoria(nome_usuario, nova_senha):
    """Atualiza a senha e desabilita a troca obrigatória (usado no primeiro acesso).

    Retorna True se a atualização foi bem-sucedida, False em caso de erro.
    """
    try:
        with get_db_usuarios() as conn:
            conn.cursor().execute(
                "UPDATE usuarios SET senha = ?, precisa_mudar_senha = 0 WHERE nome = ?",
                (nova_senha, nome_usuario)
            )
            conn.commit()
        return True
    except Exception:
        return False

def adicionar_usuario(nome, senha, perfil):
    """Adiciona novo usuário. Retorna True se sucesso, False se nome já existe"""
    with get_db_usuarios() as conn:
        try:
            conn.cursor().execute(
                "INSERT INTO usuarios (nome, senha, perfil, precisa_mudar_senha) VALUES (?, ?, ?, 1)",
                (nome, senha, perfil)
            )
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

def admin_editar_usuario(nome_atual, novo_nome, nova_senha, novo_perfil):
    """Edita um usuário (admin). Se nova_senha vazia, não altera a senha"""
    with get_db_usuarios() as conn:
        c = conn.cursor()
        if nova_senha.strip():
            c.execute(
                "UPDATE usuarios SET nome=?, senha=?, perfil=?, precisa_mudar_senha=1 WHERE nome=?",
                (novo_nome, nova_senha, novo_perfil, nome_atual)
            )
        else:
            c.execute(
                "UPDATE usuarios SET nome=?, perfil=? WHERE nome=?",
                (novo_nome, novo_perfil, nome_atual)
            )
        conn.commit()

def deletar_usuario(nome_usuario):
    """Remove um usuário do sistema"""
    with get_db_usuarios() as conn:
        conn.cursor().execute("DELETE FROM usuarios WHERE nome = ?", (nome_usuario,))
        conn.commit()

def obter_perfil_usuario(nome_usuario):
    """Retorna o perfil de um usuário pelo nome"""
    with get_db_usuarios() as conn:
        c = conn.cursor()
        c.execute("SELECT perfil FROM usuarios WHERE nome = ?", (nome_usuario,))
        resultado = c.fetchone()
        return resultado[0] if resultado else None

def obter_todos_usuarios():
    """Retorna DataFrame com todos os usuários e suas informações"""
    with get_db_usuarios() as conn:
        df = pd.read_sql_query(
            "SELECT nome, perfil, precisa_mudar_senha FROM usuarios ORDER BY nome", 
            conn
        )
        return df

# ==========================================
# FUNÇÕES PARA APP.PY
# ==========================================
def validar_login(user, pw):
    """Valida login e configura sessão se válido"""
    res = autenticar_usuario(user, pw)
    if res:
        perfil, precisa_mudar = res
        token = criar_sessao_db(user)
        st.session_state.token = token
        st.session_state.autenticado = True
        st.session_state.usuario = user
        st.session_state.perfil = perfil
        # Propaga a flag de troca obrigatória para a sessão (0 ou 1)
        try:
            st.session_state.precisa_mudar_senha = int(precisa_mudar)
        except Exception:
            st.session_state.precisa_mudar_senha = 0
        return True
    return False

def verificar_sessao():
    """Verifica se há sessão válida persistida e configura o estado"""
    if 'token' in st.session_state:
        nome = validar_e_atualizar_sessao(st.session_state.token)
        if nome and nome != "EXPIRADO":
            st.session_state.autenticado = True
            st.session_state.usuario = nome
            st.session_state.perfil = obter_perfil_usuario(nome)
            # Busca também a flag de troca obrigatória e armazena na sessão
            try:
                with get_db_usuarios() as conn:
                    c = conn.cursor()
                    c.execute("SELECT precisa_mudar_senha FROM usuarios WHERE nome = ?", (nome,))
                    r = c.fetchone()
                    st.session_state.precisa_mudar_senha = int(r[0]) if r and r[0] is not None else 0
            except Exception:
                st.session_state.precisa_mudar_senha = 0
        else:
            # Sessão inválida, limpa
            if 'token' in st.session_state:
                del st.session_state.token
            st.session_state.autenticado = False

def encerrar_sessao():
    """Encerra a sessão atual"""
    if 'token' in st.session_state:
        apagar_sessao_db(st.session_state.token)
        del st.session_state.token
    st.session_state.autenticado = False
    if 'usuario' in st.session_state:
        del st.session_state.usuario
    if 'perfil' in st.session_state:
        del st.session_state.perfil