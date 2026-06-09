import streamlit as st
import pandas as pd
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Border, Side, Alignment
from openpyxl.utils import get_column_letter
from database import get_db_chamados
from config import CORES


def build_excel_bytes(df: pd.DataFrame) -> bytes:
    rename_map = {
        "unidade": "Unidade",
        "setor": "Setor",
        "equipamento": "Equipamento",
        "empresa": "Empresa",
        "tecnico_suporte": "Técnico Responsável",
        "os_retirada": "Ordem de Serviço",
        "data_chamado": "Data Abertura",
        "os_manutencao": "O.S Manutenção",
        "data_manutencao": "Data Manutenção",
        "status_global": "Status Final",
        "data_conclusao": "Data Conclusão",
        "peca_solicitada": "Solicitar Compras (Sim/Não)",
        "id_pedido_compras": "ID SC (Conecta)",
        "data_solicitacao": "Data do Pedido",
        "data_liberacao_estoque": "Data da Liberação",
        "os_entrega": "O.S Devolução",
        "data_entrega": "Data de Devolução"
    }

    df_export = df.copy()
    df_export = df_export.drop(columns=[col for col in ['relato_assistencia', 'defeito_relatado'] if col in df_export.columns])

    df_export['Solicitar Compras (Sim/Não)'] = df_export['peca_solicitada'].fillna('').replace({None: ''}).astype(str)
    df_export['Solucionado (Sim/Não)'] = df_export['status_global'].apply(
        lambda x: 'Sim' if isinstance(x, str) and 'devolvido' in x.lower() else 'Não'
    )
    df_export = df_export.rename(columns=rename_map)

    export_columns = [
        "Unidade",
        "Setor",
        "Equipamento",
        "Empresa",
        "Técnico Responsável",
        "Ordem de Serviço",
        "Data Abertura",
        "O.S Manutenção",
        "Data Manutenção",
        "Solucionado (Sim/Não)",
        "Data Conclusão",
        "Solicitar Compras (Sim/Não)",
        "ID SC (Conecta)",
        "Data do Pedido",
        "Data da Liberação",
        "O.S Devolução",
        "Data Devolução",
        "Status Final"
    ]

    for col in export_columns:
        if col not in df_export.columns:
            df_export[col] = ""

    df_export = df_export[export_columns].fillna("")

    wb = Workbook()
    ws = wb.active
    ws.title = "Relatório"

    # Cabeçalho de blocos
    bloco_infos = [
        ("SUPORTE (RETIRADA)", 1, 7, "FF2E75B6", "FFB7D7F6"),
        ("ASSISTÊNCIA TÉCNICA", 8, 11, "FFB23A48", "FFF8BBD0"),
        ("SUPRIMENTOS (ESTOQUE)", 12, 15, "FF1B5E20", "FFC8E6C9"),
        ("SUPORTE (DEVOLUÇÃO)", 16, 19, "FFF57F17", "FFFFF9C4")
    ]

    header_font = Font(name="Calibri", size=11, bold=True, color="FF000000")
    block_font = Font(name="Calibri", size=12, bold=True, color="FFFFFFFF")
    subheader_font = Font(name="Calibri", size=10, bold=True, color="FF000000")
    border = Border(
        left=Side(style="thin", color="FF666666"),
        right=Side(style="thin", color="FF666666"),
        top=Side(style="thin", color="FF666666"),
        bottom=Side(style="thin", color="FF666666")
    )
    center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for title, start_col, end_col, color, sub_color in bloco_infos:
        ws.merge_cells(start_row=1, start_column=start_col, end_row=1, end_column=end_col)
        cell = ws.cell(row=1, column=start_col)
        cell.value = title
        cell.fill = PatternFill(fill_type="solid", fgColor=color)
        cell.font = block_font
        cell.alignment = center_align
        for col in range(start_col, end_col + 1):
            tmp = ws.cell(row=1, column=col)
            tmp.border = border

    for idx, col_name in enumerate(export_columns, start=1):
        cell = ws.cell(row=2, column=idx)
        cell.value = col_name
        block_index = next(
            (i for i, (_, start_col, end_col, _, _) in enumerate(bloco_infos) if start_col <= idx <= end_col),
            0
        )
        sub_color = bloco_infos[block_index][4]
        cell.fill = PatternFill(fill_type="solid", fgColor=sub_color)
        cell.font = subheader_font
        cell.alignment = center_align
        cell.border = border

    for row_idx, row in enumerate(df_export.itertuples(index=False), start=3):
        for col_idx, value in enumerate(row, start=1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.value = "" if value is None else str(value)
            cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
            cell.border = border

    for idx, column_cells in enumerate(ws.columns, start=1):
        max_length = max(len(str(cell.value or "")) for cell in column_cells)
        ws.column_dimensions[get_column_letter(idx)].width = min(max_length + 2, 40)

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output.getvalue()


def tela_relatorios():
    st.title("📈 Relatórios de Chamados")
    st.markdown(
        "Use os filtros abaixo para ajustar os dados e exportar relatórios atualizados sobre o andamento dos chamados."
    )

    with get_db_chamados() as conn:
        df = pd.read_sql_query("SELECT * FROM retiradas ORDER BY id DESC", conn)

    if df.empty:
        st.info("Nenhum registro de chamado encontrado para gerar relatório.")
        return

    with st.expander("🔍 Filtros de Relatório", expanded=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            busca_os = st.text_input("Buscar O.S. / Unidade:", placeholder="Digite número ou unidade")
            e_list = ["Todos"] + sorted(df['equipamento'].dropna().unique().tolist())
            f_equip = st.selectbox("Equipamento:", e_list)
        with c2:
            u_list = ["Todas"] + sorted(df['unidade'].dropna().unique().tolist())
            f_und = st.selectbox("Unidade:", u_list)
            t_list = ["Todos"] + sorted(df['tecnico_suporte'].dropna().unique().tolist())
            f_tec = st.selectbox("Técnico:", t_list)
        with c3:
            s_list = ["Todos"] + sorted(df['status_global'].dropna().unique().tolist())
            f_status = st.selectbox("Status Global:", s_list)
            mostrar_devolvidas = st.checkbox("Incluir devolvidas", value=True)

    df_f = df.copy()
    if busca_os:
        df_f = df_f[df_f['os_retirada'].astype(str).str.contains(busca_os, case=False, na=False) |
                    df_f['unidade'].astype(str).str.contains(busca_os, case=False, na=False)]
    if f_equip != "Todos":
        df_f = df_f[df_f['equipamento'] == f_equip]
    if f_und != "Todas":
        df_f = df_f[df_f['unidade'] == f_und]
    if f_tec != "Todos":
        df_f = df_f[df_f['tecnico_suporte'] == f_tec]
    if f_status != "Todos":
        df_f = df_f[df_f['status_global'] == f_status]
    if not mostrar_devolvidas:
        df_f = df_f[~df_f['status_global'].astype(str).str.contains('Devolvido', case=False, na=False)]

    st.markdown("---")
    st.subheader("Resumo do Relatório")

    total = len(df_f)
    concluido = df_f['status_global'].astype(str).str.contains('Devolvido', case=False, na=False).sum()
    em_andamento = total - concluido
    por_status = df_f['status_global'].value_counts().reset_index()

    col1, col2, col3 = st.columns(3)
    col1.metric("Chamados no relatório", total)
    col2.metric("Em andamento", em_andamento)
    col3.metric("Finalizados", concluido)

    st.markdown("#### Contagem por status")
    st.dataframe(por_status.rename(columns={'index': 'Status', 'status_global': 'Quantidade'}), hide_index=True, use_container_width=True)

    df_f_preview = df_f.drop(columns=[col for col in ['relato_assistencia', 'defeito_relatado'] if col in df_f.columns], errors='ignore')

    st.markdown("#### Tabela de dados filtrada")
    st.dataframe(df_f_preview.reset_index(drop=True), hide_index=True, use_container_width=True)

    csv_data = df_f_preview.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="🔽 Exportar relatório como CSV",
        data=csv_data,
        file_name="relatorio_chamados.csv",
        mime="text/csv",
        help="Baixe os dados filtrados para análise em Excel ou outra ferramenta."
    )

    xlsx_data = build_excel_bytes(df_f)
    st.download_button(
        label="🔽 Exportar relatório como Excel",
        data=xlsx_data,
        file_name="relatorio_chamados.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        help="Baixe o relatório filtrado já formatado no padrão Excel."
    )
