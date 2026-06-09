# ==========================================
# CONFIGURAÇÕES DO SISTEMA
# ==========================================

# Nome do sistema (título na aba do navegador)
TITULO_SISTEMA = "Gestão de Equipamentos"

# Ícone da aba do navegador (emoji)
ICONE_PAGINA = "📋"

# Tempo de expiração da sessão em segundos (padrão: 300 = 5 minutos)
TEMPO_EXPIRACAO_SESSAO = 300

# Empresas disponíveis no radio button
EMPRESAS = ["Rio Negro", "Rio Solimões"]

# Perfis de usuário disponíveis
PERFIS = ["Admin", "Suporte", "Assistência", "Visualizador"]

# Senha padrão para novos usuários
SENHA_DEFAULT_NOVO_USUARIO = "123"

# Nome do banco de dados de chamados
DB_CHAMADOS = "retiradas.db"

# Nome do banco de dados de usuários
DB_USUARIOS = "usuarios.db"

# ==========================================
# CORES DO TEMA (CSS)
# ==========================================
CORES = {
    "fundo_principal": "#0e1117",
    "fundo_container": "#161b22",
    "borda_container": "#2d333b",
    "borda_card": "#30363d",
    "cor_primaria": "#58a6ff",
    "verde_botao": "#238636",
    "verde_botao_hover": "#2ea043",
    "fundo_input": "#21262d",
    "borda_input": "#484f58",
    "texto_input": "#f0f6fc",
    "placeholder": "#8b949e",
    "sidebar": "#0d1117",
    # Status
    "status_aguardando": "#6e7681",
    "status_bancada": "#1f6feb",
    "status_estoque": "#d29922",
    "status_pronto": "#238636",
    "status_devolvido": "#8b949e",
}