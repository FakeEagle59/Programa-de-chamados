import pandas as pd
pd.set_option('display.max_columns', 50)
df = pd.read_excel('planilha de chamados.xlsx', header=None)
print('shape:', df.shape)
print(df.head(20).to_string(index=False))
