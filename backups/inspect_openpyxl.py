from openpyxl import load_workbook
wb = load_workbook('planilha de chamados.xlsx', read_only=True)
ws = wb.active
for i,row in enumerate(ws.iter_rows(values_only=True)):
    print(i+1, row)
    if i>=14:
        break
