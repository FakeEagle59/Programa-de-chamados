import ast, traceback
s = open('tela_status.py', encoding='utf-8').read()
try:
    ast.parse(s)
    print('PARSE_OK')
except Exception as e:
    traceback.print_exc()
    print(type(e), e)
