from openpyxl import load_workbook
wb = load_workbook('planilha de chamados.xlsx', read_only=True)
ws = wb.active
for i,row in enumerate(ws.iter_rows(values_only=True), start=1):
    print(i, row)
    if i>=20:
        break
