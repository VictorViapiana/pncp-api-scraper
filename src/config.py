# ==============================================================================
# CONFIGURAÇÃO DE ESCOPO TEMPORAL (MANTER APENAS UMA VARIÁVEL COMO TRUE)
# ==============================================================================
# Define a variável booleana que desativa a busca pelo mês completo.
BUSCAR_MES_TODO = False
# Define a variável booleana que desativa a busca dos últimos 7 dias úteis.
BUSCAR_ULTIMOS_7_DIAS = True
# Define a variável booleana que ativa a busca exclusivamente para a data corrente (hoje).
BUSCAR_APENAS_HOJE = False

# ==============================================================================
# CONFIGURAÇÕES DA API E REQUISIÇÕES
# ==============================================================================
# Limite máximo de registros requisitados por página (evita erro HTTP 400).
TAMANHO_LOTE = 50 

# Limites de espera e retentativas para lidar com lentidão na API do PNCP.
TIMEOUT_LISTAGEM = 60
TIMEOUT_DETALHE = 25
MAX_TENTATIVAS = 5
PAUSA_RETRY_BASE = 5

# Estados brasileiros que serão mapeados pelo algoritmo.
ESTADOS_ALVO = [
    "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG", 
    "PA", "PB", "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO"
]

# Assinaturas de navegadores (User-Agents) para rotacionamento e evasão de bloqueios.
LISTA_USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:123.0) Gecko/20100101 Firefox/123.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36'
]

# ==============================================================================
# DIRETRIZES DE FILTRAGEM (REGRAS DE NEGÓCIO)
# ==============================================================================
# Palavras-chave negativas para descarte imediato de licitações fora do escopo.
NEGATIVE_KEYWORDS = [
    "obra", "engenharia civil", "pavimentação", "combustível", 
    "vigilância", "limpeza", "mobiliário", "construção", "impressão gráfica", 
    "videomonitoramento", "locação de equipamentos", "equipamentos", "adobe",
    "fornecimento de equipamentos", "antivírus", "equipamento", "cad", "autocad",
    "reforma", "manutenção predial", "notebook", "computador", "impressora", 
    "servidor", "storage", "cabeamento", "redes", "fibra óptica", "telefonia", 
    "pabx", "link de internet", "cftv", "alarme", "segurança física", "portaria",
    "medicamento", "hospitalar", "clínico", "alimento", "alimentício", "merenda",
    "veículo", "peças", "ar condicionado", "terceirizado", "evento", "show",
    "palco", "transporte", "locação de veículo", "combustíveis", "pneu", "médico",
    "gêneros alimentícios", "hortifrutigranjeiros", "carne", "leite", "uniforme"
]

# Palavras-chave positivas que indicam alto valor comercial de TI e oportunidade de venda.
POSITIVE_KEYWORDS = [
    "whatsapp", " api ", "chatbot", "omnichannel", "atendimento digital", 
    "integração", "middleware", "crm", " erp ", "automação", "mensageria",
    "inteligência artificial", "saas", "cloud", "help desk", "integrações",
    "atendimento multicanal", "plataforma web", "web", "painel administrativo",
    "notificações", "comunicação digital", "canal digital", "canais digitais", 
    "atendimento automatizado", "webservice", "hub de integração", " hub ",
    "microserviços", "integração rest", "openai", " meta ", "microsoft",
    "azure", "aws", "e-commerce", "integração de sistemas", "soap", "sistema web", 
    "plataforma digital", "workflow", "bpm", " rpa ", " ocr ", " sac ", "dashboard",
    "business intelligence", "etl", "marketplace", "integração erp", "migração de dados",
    "banco de dados", "postgresql", "mysql"
]