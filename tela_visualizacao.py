import streamlit as st
import pandas as pd
from database import get_db_chamados
from config import CORES


def tela_visualizacao():
    st.title("👀 Painel de Visualização")
    st.markdown(
        "Aqui você acompanha em tempo real o andamento dos chamados, sem editar nada."
    )

    with get_db_chamados() as conn:
        df = pd.read_sql_query(
            """
            SELECT * FROM retiradas
            ORDER BY
              CASE WHEN status_global = 'Aguardando Recebimento' THEN 1 ELSE 0 END ASC,
              data_chamado DESC,
              id DESC
            """,
            conn
        )

    # Fallback em Pandas: garante que 'Aguardando Recebimento' fique por último
    if not df.empty:
        df['data_chamado'] = pd.to_datetime(df['data_chamado'], dayfirst=True, errors='coerce')
        df['__prio__'] = (df['status_global'] == 'Aguardando Recebimento').astype(int)
        df = df.sort_values(['__prio__', 'data_chamado', 'id'], ascending=[True, False, False])
        df = df.drop(columns=['__prio__'])

    if df.empty:
        st.info("Nenhum chamado registrado no momento.")
        return

    df['Atualizado em'] = pd.to_datetime('now')
    df['Status Resumido'] = df['status_global'].fillna('Sem status')

    total = len(df)
    concluido = df['Status Resumido'].astype(str).str.contains('Devolvido', case=False, na=False).sum()
    em_andamento = total - concluido

    col1, col2, col3 = st.columns([2, 2, 2])
    col1.metric("Chamados registrados", total)
    col2.metric("Em andamento", em_andamento)
    col3.metric("Finalizados", concluido)

    st.markdown("---")
    st.write("### Chamados em tempo real")

    df_visual = df[[
        'os_retirada', 'unidade', 'setor', 'equipamento', 'tecnico_suporte',
        'status_global', 'data_chamado', 'os_entrega', 'data_entrega',
        'tecnico_entrega'
    ]].rename(columns={
        'os_retirada': 'O.S.',
        'unidade': 'Unidade',
        'setor': 'Setor',
        'equipamento': 'Equipamento',
        'tecnico_suporte': 'Técnico',
        'status_global': 'Status',
        'data_chamado': 'Data Retirada',
        'os_entrega': 'O.S. de Entrega',
        'data_entrega': 'Data de Entrega',
        'tecnico_entrega': 'Técnico de Entrega'
    })

    st.info(
        "📌 A informação de entrega só é preenchida quando o chamado é entregue. "
        "Até lá, os campos de entrega ficam em branco para refletir o fluxo correto."
    )

    def style_status(col):
        def style_cell(valor):
            texto = str(valor).lower()
            if 'retirado' in texto or 'manutenção' in texto and 'devolvido' not in texto:
                return 'background-color: #d29922; color: white; font-weight: 600;'
            if 'manutenção' in texto or 'bancada' in texto or 'assistência' in texto:
                return 'background-color: #1f6feb; color: white; font-weight: 600;'
            if 'estoque' in texto or 'solicitação de estoque' in texto or 'solicitacao de estoque' in texto:
                return 'background-color: #d32f2f; color: white; font-weight: 600;'
            if 'devolver' in texto or 'devolução' in texto or 'devolver para unidade' in texto:
                return 'background-color: #fb8c00; color: white; font-weight: 600;'
            if 'devolvido' in texto or 'finalizado' in texto:
                return 'background-color: #238636; color: white; font-weight: 600;'
            return 'background-color: #8b949e; color: white; font-weight: 600;'

        return [style_cell(v) for v in col]

    st.dataframe(
        df_visual.style.apply(style_status, subset=['Status']),
        hide_index=True,
        use_container_width=True
    )

    st.info("🔄 Atualize a página para ver novos chamados e mudanças de status.")
