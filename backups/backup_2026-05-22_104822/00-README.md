# Sistema de Gestão de Chamados de Retirada

Sistema para gerenciamento de equipamentos em manutenção, com fluxo de retirada → assistência → estoque → devolução.

## 📁 Estrutura dos Arquivos

```
Programa_de_chamados_v2/
├── app.py              # Arquivo principal (ponto de entrada)
├── config.py           # Configurações do sistema (títulos, cores, etc)
├── database.py         # Conexões e criação das tabelas SQLite
├── style.py            # CSS customizado (tema escuro)
├── usuarios.py         # Funções de autenticação e gerenciamento de usuários
├── chamados.py         # Funções de CRUD dos chamados/retiradas
├── ui_components.py    # Componentes de interface (cards, badges)
├── tela_dashboard.py   # Página do dashboard/painel
├── tela_suporte.py     # Página de registro de retirada
├── tela_admin.py       # Página de gerenciamento de usuários
├── .streamlit/
│   └── config.toml     # Configuração do tema Streamlit
└── README.md           # Este arquivo
```

## ⚙️ Configurações (config.py)

Para personalizar o sistema, edite o arquivo `config.py`:

| Variável | Descrição | Padrão |
|----------|-----------|--------|
| `TITULO_SISTEMA` | Nome na aba do navegador | "Gestão de Equipamentos" |
| `ICONE_PAGINA` | Emoji na aba | "📋" |
| `TEMPO_EXPIRACAO_SESSAO` | Tempo de sessão em segundos | 300 (5 min) |
| `EMPRESAS` | Lista de empresas no radio | ["Rio Negro", "Rio Solimões"] |
| `PERFIS` | Perfis disponíveis | ["Admin", "Suporte", "Assistência"] |
| `SENHA_DEFAULT_NOVO_USUARIO` | Senha padrão para novos usuários | "123" |
| `DB_CHAMADOS` | Nome do banco de chamados | "retiradas.db" |
| `DB_USUARIOS` | Nome do banco de usuários | "usuarios.db" |
| `CORES` | Dicionário de cores CSS | (cores do tema escuro) |

## 🚀 Como Executar

```powershell
cd "c:\Users\Yuri\Documents\Programa_de_chamados_v2"
streamlit run app.py
```

## 👤 Usuário Padrão

- **Login:** Admin
- **Senha:** admin

## 📊 Fluxo de Status

```
Na Bancada (Assistência) → Aguardando Estoque → Pronto para Devolução (Suporte) → Devolvido
```

## 🔧 Personalização de Cores

No arquivo `config.py`, a seção `CORES` controla a aparência:

```python
CORES = {
    "fundo_principal": "#0e1117",    # Fundo geral
    "cor_primaria": "#58a6ff",       # Azul dos títulos
    "status_bancada": "#1f6feb",     # Azul do status "Na Bancada"
    "status_estoque": "#d29922",     # Amarelo do status "Aguardando Peça"
    "status_pronto": "#238636",      # Verde do status "Pronto"
    "status_devolvido": "#8b949e",  # Cinza do status "Devolvido"
    # ...outras cores
}
```

## 📝 Bancos de Dados

O sistema cria automaticamente dois arquivos SQLite:
- `retiradas.db` — Armazena os chamados
- `usuarios.db` — Armazena usuários e sessões

Esses arquivos são criados na pasta onde o app.py está sendo executado.