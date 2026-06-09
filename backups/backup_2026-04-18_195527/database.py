import sqlite3
import pandas as pd
from config import DB_CHAMADOS, DB_USUARIOS

# ==========================================
# CONEXÕES COM O BANCO DE DADOS
# ==========================================
def get_db_chamados():
    """Retorna conexão com banco de dados de chamados"""
    return sqlite3.connect(DB_CHAMADOS, check_same_thread=False)

def get_db_usuarios():
    """Retorna conexão com banco de dados de usuários"""
    return sqlite3.connect(DB_USUARIOS, check_same_thread=False)

# ==========================================
# CRIAÇÃO DAS TABELAS E MIGRAÇÕES
# ==========================================
def criar_tabelas():
    """Cria as tabelas do banco de dados se não existirem e aplica migrações"""
    
    # --- Tabela de Chamados (Retiradas) ---
    with get_db_chamados() as conn:
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS retiradas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                os_retirada TEXT,
                data_chamado DATE,
                unidade TEXT,
                setor TEXT,
                equipamento TEXT,
                empresa TEXT,
                tecnico_suporte TEXT,
                status_global TEXT,
                os_manutencao TEXT,
                data_manutencao DATE,
                relato_assistencia TEXT,
                sub_status_assist TEXT,
                data_conclusao DATE,
                peca_solicitada TEXT,
                data_solicitacao DATE,
                os_entrega TEXT,
                data_entrega DATE,
                tecnico_entrega TEXT,
                defeito_relatado TEXT
            )
        ''')
        
        # Lógica de Migração Automática
        c.execute("PRAGMA table_info(retiradas)")
        cols = [col[1] for col in c.fetchall()]
        
        if "defeito_relatado" not in cols:
            c.execute("ALTER TABLE retiradas ADD COLUMN defeito_relatado TEXT")
            
        if "tecnico_entrega" not in cols:
            c.execute("ALTER TABLE retiradas ADD COLUMN tecnico_entrega TEXT")
        
        conn.commit()

    # --- Tabela de Usuários e Sessões ---
    with get_db_usuarios() as conn:
        c = conn.cursor()
        
        c.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT UNIQUE,
                senha TEXT,
                perfil TEXT,
                precisa_mudar_senha INTEGER DEFAULT 0
            )
        ''')
        
        c.execute('''
            CREATE TABLE IF NOT EXISTS sessoes (
                token TEXT PRIMARY KEY,
                nome_usuario TEXT,
                ultima_atividade TEXT
            )
        ''')
        
        c.execute("SELECT COUNT(*) FROM usuarios")
        if c.fetchone()[0] == 0:
            c.execute(
                "INSERT INTO usuarios (nome, senha, perfil, precisa_mudar_senha) VALUES (?, ?, ?, ?)",
                ("Admin", "admin", "Admin", 0)
            )
        
        conn.commit()

# Executa a criação ao importar o módulo
criar_tabelas()