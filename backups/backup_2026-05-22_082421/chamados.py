from datetime import date, datetime
import sqlite3
import pandas as pd
from database import get_db_chamados

# ==========================================
# FUNÇÕES DE VALIDAÇÃO E BUSCA
# ==========================================

def verificar_os_existe(os_numero):
    """Verifica se uma OS já existe no banco de dados"""
    with get_db_chamados() as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM retiradas WHERE os_retirada = ?", (os_numero,))
        return c.fetchone()[0] > 0

def listar_todos_chamados():
    """Retorna todos os chamados ordenados por status"""
    with get_db_chamados() as conn:
        df = pd.read_sql_query('''
            SELECT * FROM retiradas 
            ORDER BY CASE WHEN status_global != 'Devolvido (Finalizado)' THEN 1 ELSE 2 END, id DESC
        ''', conn)
        return df

def buscar_chamados(filtro_os="", filtro_status="", filtro_mes=""):
    """Busca chamados com filtros opcionais"""
    with get_db_chamados() as conn:
        df = pd.read_sql_query("SELECT * FROM retiradas", conn)
    
    if not df.empty:
        if filtro_os:
            df = df[
                df['os_retirada'].astype(str).str.contains(filtro_os, case=False, na=False) |
                df['unidade'].str.contains(filtro_os, case=False, na=False)
            ]
        
        if filtro_status and filtro_status != "Todos":
            df = df[df['status_global'].str.contains(filtro_status, case=False, na=False)]
        
        if filtro_mes and filtro_mes != "Todos os Meses":
            num_mes = filtro_mes.split(" - ")[0]
            df = df[df['data_chamado'].astype(str).str.contains(f"-{num_mes}-", na=False)]

    return df            

# ==========================================
# FUNÇÕES DE MOVIMENTAÇÃO E STATUS
# ==========================================

def salvar_retirada(os, data, unidade, setor, equip, empresa, defeito, tecnico):
    """Salva uma nova retirada com status inicial de Aguardando"""
    with get_db_chamados() as conn:
        c = conn.cursor()
        c.execute('''
            INSERT INTO retiradas (
                os_retirada, data_chamado, unidade, setor, equipamento, empresa,
                defeito_relatado, tecnico_suporte, status_global, sub_status_assist, relato_assistencia
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            os, data, unidade, setor, equip, empresa, defeito, tecnico,
            "Aguardando Recebimento", "Aberto", ""
        ))
        conn.commit()

def registrar_inicio_manutencao(id_item, nome_tecnico, os_manutencao):
    """Muda para Bancada e registra a O.S. de Manutenção"""
    with get_db_chamados() as conn:
        c = conn.cursor()
        data_hora = datetime.now().strftime("%d/%m/%Y %H:%M")
        relato_inicial = f"[{data_hora}] {nome_tecnico}: Equipamento recebido. O.S. Assistência: {os_manutencao}\n"
        
        c.execute('''
            UPDATE retiradas SET 
                status_global = 'Na Bancada (Assistência)',
                os_manutencao = ?,
                relato_assistencia = ?
            WHERE id = ?
        ''', (os_manutencao, relato_inicial, id_item))
        conn.commit()

def atualizar_status_bancada(id_item, nome_tecnico, novo_status, novo_relato):
    """Atualiza o status do dropdown e adiciona um novo relato ao histórico"""
    with get_db_chamados() as conn:
        c = conn.cursor()
        c.execute("SELECT relato_assistencia FROM retiradas WHERE id = ?", (id_item,))
        relato_antigo = c.fetchone()[0] or ""
        
        data_hora = datetime.now().strftime("%d/%m/%Y %H:%M")
        texto_adicional = f"[{data_hora}] {nome_tecnico} mudou status para '{novo_status}': {novo_relato}\n"
        relato_completo = relato_antigo + texto_adicional

        c.execute('''
            UPDATE retiradas SET 
                status_global = ?,
                relato_assistencia = ?
            WHERE id = ?
        ''', (novo_status, relato_completo, id_item))
        conn.commit()

def finalizar_chamado(id_item, nome_suporte, os_entrega, data_entrega):
    """Muda o status para Devolvido e grava quem entregou na coluna tecnico_entrega"""
    with get_db_chamados() as conn:
        c = conn.cursor()
        
        c.execute("SELECT relato_assistencia FROM retiradas WHERE id = ?", (id_item,))
        resultado = c.fetchone()
        relato_antigo = resultado[0] if resultado and resultado[0] else ""
        
        data_hora = datetime.now().strftime("%d/%m/%Y %H:%M")
        texto_final = f"\n[{data_hora}] {nome_suporte} (Suporte) finalizou o chamado. Entrega via O.S.: {os_entrega}"
        relato_completo = relato_antigo + texto_final

        c.execute('''
            UPDATE retiradas SET 
                status_global = 'Devolvido (Finalizado)',
                os_entrega = ?,
                data_entrega = ?,
                tecnico_entrega = ?,
                relato_assistencia = ?
            WHERE id = ?
        ''', (os_entrega, data_entrega, nome_suporte, relato_completo, id_item))
        conn.commit()

def reabrir_chamado(id_item):
    """Reabre um chamado que estava concluído"""
    with get_db_chamados() as conn:
        conn.cursor().execute('''
            UPDATE retiradas SET
                status_global = 'Na Bancada (Assistência)',
                sub_status_assist = 'Aberto',
                os_entrega = NULL,
                data_entrega = NULL,
                peca_solicitada = 'Não'
            WHERE id = ?
        ''', (id_item,))
        conn.commit()