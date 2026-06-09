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


def salvar_retirada_importada(os, data, unidade, setor, equip, empresa, tecnico, status, os_entrega=None, data_entrega=None, tecnico_entrega=None, relato=None):
    """Salva uma retirada importada diretamente da planilha."""
    with get_db_chamados() as conn:
        c = conn.cursor()
        c.execute('''
            INSERT INTO retiradas (
                os_retirada, data_chamado, unidade, setor, equipamento, empresa,
                defeito_relatado, tecnico_suporte, status_global, sub_status_assist,
                relato_assistencia, os_entrega, data_entrega, tecnico_entrega
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            os, data, unidade, setor, equip, empresa,
            '', tecnico, status or 'Aguardando Recebimento', 'Aberto',
            relato or '', os_entrega, data_entrega, tecnico_entrega
        ))
        conn.commit()


def obter_todas_retiradas():
    """Retorna todos os registros de retiradas"""
    with get_db_chamados() as conn:
        return pd.read_sql_query("SELECT * FROM retiradas ORDER BY id DESC", conn)


def atualizar_retirada_admin(id_item, status, relato, os_entrega, data_entrega, tecnico_entrega):
    """Atualiza campos de retirada sob controle do administrador."""
    with get_db_chamados() as conn:
        c = conn.cursor()
        c.execute('''
            UPDATE retiradas SET
                status_global = ?,
                relato_assistencia = ?,
                os_entrega = ?,
                data_entrega = ?,
                tecnico_entrega = ?
            WHERE id = ?
        ''', (status, relato, os_entrega, data_entrega, tecnico_entrega, id_item))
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

def atualizar_status_bancada(
    id_item,
    nome_tecnico,
    novo_status,
    novo_relato,
    id_pedido_compras=None,
    data_solicitacao=None,
    data_conclusao=None,
    data_liberacao_estoque=None,
    peca_solicitada=None
):
    """Atualiza o status do dropdown e adiciona um novo relato ao histórico"""
    with get_db_chamados() as conn:
        c = conn.cursor()
        c.execute("SELECT relato_assistencia FROM retiradas WHERE id = ?", (id_item,))
        resultado = c.fetchone()
        relato_antigo = resultado[0] if resultado and resultado[0] else ""
        
        data_hora = datetime.now().strftime("%d/%m/%Y %H:%M")
        texto_adicional = f"[{data_hora}] {nome_tecnico} mudou status para '{novo_status}': {novo_relato}\n"
        relato_completo = relato_antigo + texto_adicional

        updates = ["status_global = ?", "relato_assistencia = ?"]
        params = [novo_status, relato_completo]

        if id_pedido_compras is not None:
            updates.append("id_pedido_compras = ?")
            params.append(id_pedido_compras)

        if data_solicitacao is not None:
            updates.append("data_solicitacao = ?")
            params.append(data_solicitacao)

        if data_conclusao is not None:
            updates.append("data_conclusao = ?")
            params.append(data_conclusao)

        if data_liberacao_estoque is not None:
            updates.append("data_liberacao_estoque = ?")
            params.append(data_liberacao_estoque)

        if peca_solicitada is not None:
            updates.append("peca_solicitada = ?")
            params.append(peca_solicitada)

        params.append(id_item)
        c.execute(f"UPDATE retiradas SET {', '.join(updates)} WHERE id = ?", params)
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


# ==========================================
# FUNÇÕES ADMINISTRATIVAS / AUDITORIA
# ==========================================
def log_admin_action(usuario_admin, acao, alvo_tabela, registro_id, detalhe=""):
    """Registra ação administrativa na tabela admin_logs"""
    try:
        from database import get_db_usuarios
        with get_db_usuarios() as conn:
            c = conn.cursor()
            c.execute(
                "INSERT INTO admin_logs (usuario_admin, acao, alvo_tabela, registro_id, detalhe, data_hora) VALUES (?, ?, ?, ?, ?, ?)",
                (usuario_admin, acao, alvo_tabela, registro_id, detalhe, datetime.now().isoformat())
            )
            conn.commit()
    except Exception:
        # Não propaga exceção de log para não interromper fluxo principal
        pass


def assign_tecnico(id_item, tecnico_nome, campo_tecnico='tecnico_suporte', admin_user=None):
    """Atribui ou reatribui um técnico a um registro de retiradas.

    campo_tecnico: 'tecnico_suporte' ou 'tecnico_entrega'
    """
    if campo_tecnico not in ('tecnico_suporte', 'tecnico_entrega'):
        raise ValueError('campo_tecnico inválido')
    with get_db_chamados() as conn:
        c = conn.cursor()
        c.execute(f"UPDATE retiradas SET {campo_tecnico} = ? WHERE id = ?", (tecnico_nome, id_item))
        conn.commit()
    detalhe = f"Atribuído {tecnico_nome} em {campo_tecnico}"
    if admin_user:
        log_admin_action(admin_user, 'assign_tecnico', 'retiradas', id_item, detalhe)


def alterar_responsavel_retirada(id_item, novo_responsavel, admin_user=None):
    """Altera retroativamente o responsável pela retirada."""
    with get_db_chamados() as conn:
        c = conn.cursor()
        c.execute(
            "UPDATE retiradas SET tecnico_suporte = ?, alterado_por = ?, data_alteracao = ? WHERE id = ?",
            (novo_responsavel, admin_user, datetime.now().isoformat(), id_item)
        )
        conn.commit()
    if admin_user:
        detalhe = f"novo_responsavel={novo_responsavel}"
        log_admin_action(admin_user, 'alterar_responsavel_retirada', 'retiradas', id_item, detalhe)
    return True


def admin_update_retirada(id_item, updates: dict, admin_user=None):
    """Atualização irrestrita (Admin) de campos de uma retirada.

    updates: dict coluna -> valor
    """
    if not updates:
        return False
    cols = []
    params = []
    for k, v in updates.items():
        cols.append(f"{k} = ?")
        params.append(v)
    params.append(id_item)
    sql = f"UPDATE retiradas SET {', '.join(cols)} WHERE id = ?"
    with get_db_chamados() as conn:
        c = conn.cursor()
        c.execute(sql, params)
        conn.commit()
    if admin_user:
        detalhe = f"updates={updates}"
        log_admin_action(admin_user, 'admin_update', 'retiradas', id_item, detalhe)
    return True