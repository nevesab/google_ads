import os
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env.
load_dotenv()

# --- Configurações da API ---
SERPAPI_URL = "https://serpapi.com/search"
SERPAPI_KEY = os.environ.get("SERPAPI_KEY")

# Parâmetros de busca padrão para Google Shopping
SERPAPI_SHOPPING_PARAMS = {
    "engine": "google_shopping",
    "location": "Brazil",
    "hl": "pt",     # Host language (Linguagem da interface)
    "gl": "br",     # Geolocalização (País)
    "num": "20"    # Limite padrão de resultados
}


# --- Configurações de Retry ---
MAX_RETRIES = 3
RETRY_DELAYS = [2, 5, 10] 

# --- Configurações de Busca ---
SEARCH_QUERY = "Geladeira"