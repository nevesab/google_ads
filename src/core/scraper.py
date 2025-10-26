import requests
import logging
import time
from typing import List, Dict, Any
from src.models.product_model import ProductModel
from src.utils.constants import MAX_RETRIES, RETRY_DELAYS
from src.utils.exceptions import APIKeyError, APIRateLimitError, ExtractionError, RPAException

logger = logging.getLogger('RPA_Scraper')

def get_shopping_results(query: str, api_key: str, base_params: Dict[str, str], url: str) -> List[Dict[str, Any]]:
    """
    Realiza uma busca no Google Shopping via SerpApi, com lógica de re-tentativa (Retry)
    e validação Pydantic dos resultados.
    
    Lança exceções customizadas em caso de falha não-recuperável.
    """
    if not api_key or api_key == "preenchido":
        logger.error("A chave SERPAPI_KEY não foi carregada ou não foi substituída.")
        raise APIKeyError("Chave de API do SerpApi não configurada corretamente no ambiente.")

    params = {
        **base_params,
        "q": query,
        "api_key": api_key
    }
    
    # 1. Lógica de Retry
    for attempt in range(MAX_RETRIES):
        try:
            logger.info(f"Tentativa {attempt + 1}/{MAX_RETRIES}: Buscando '{query}'...")
            
            response = requests.get(url, params=params, timeout=30) 
            response.raise_for_status() # Lança exceção para códigos de erro (4xx, 5xx)

            data = response.json()
            shopping_results = data.get("shopping_results", [])
            
            if len(shopping_results) > 20:
                logger.warning(f"API retornou {len(shopping_results)} resultados. Limitando a lista para 20 itens.")
                shopping_results = shopping_results[:20] 
            
            # 2. Validação Pydantic (Atualizado para V2)
            structured_data = []
            for item in shopping_results:
                try:
                    validated_product = ProductModel.model_validate(item)
                    
                    # CHAMA O to_dict() que força a coluna 'Link do Produto' a existir
                    structured_data.append(validated_product.to_dict()) 
                    
                except Exception as e:
                    logger.warning(f"Falha na validação Pydantic de um item. Ignorando item. Erro: {e}")
                    
            logger.info(f"Sucesso após {attempt + 1} tentativas. {len(structured_data)} produtos validados.")
            return structured_data

        except requests.exceptions.HTTPError as e:
            status_code = response.status_code
            
            # --- Tratamento de Exceções Customizadas ---
            if status_code == 1:
                raise APIKeyError(f"Falha de Autenticação (401). Verifique a chave da API.", original_exception=e)
            
            if status_code == 429:
                raise APIRateLimitError(f"Limite de requisições excedido (429). Tente novamente amanhã.", original_exception=e)
            
            if 500 <= status_code <= 599:
                 # Erro de servidor temporário - Tenta o retry
                if attempt < MAX_RETRIES - 1:
                    logger.warning(f"ERRO DE SERVIDOR TEMPORÁRIO ({status_code}). Re-tentando em {RETRY_DELAYS[attempt]}s...")
                    time.sleep(RETRY_DELAYS[attempt])
                else:
                    raise ExtractionError(f"Falha no Servidor ({status_code}) após {MAX_RETRIES} tentativas.", original_exception=e)
            else:
                 # Outros erros 4xx (Ex: 404 Not Found, 400 Bad Request)
                raise ExtractionError(f"Erro do Cliente ({status_code}). Detalhes: {e}", original_exception=e)

        except requests.exceptions.RequestException as e:
            # Erros de conexão/timeout
            if attempt < MAX_RETRIES - 1:
                logger.warning(f"ERRO DE CONEXÃO. Re-tentando em {RETRY_DELAYS[attempt]}s...")
                time.sleep(RETRY_DELAYS[attempt])
            else:
                raise ExtractionError(f"ERRO DE CONEXÃO FATAL após {MAX_RETRIES} tentativas.", original_exception=e)
                
        except Exception as e:
            # Captura erros gerais
            raise ExtractionError(f"Erro inesperado durante a extração: {e}", original_exception=e)

    return []