import logging
import os
from datetime import datetime
from src.core.scraper import get_shopping_results
from src.data.excel_handler import save_to_excel, read_and_sort_excel, format_excel_and_insert_images # RENOMEADO
from src.data.image_downloader import download_images 
from src.utils.constants import SERPAPI_KEY, SERPAPI_URL, SEARCH_QUERY, SERPAPI_SHOPPING_PARAMS
from src.utils.exceptions import APIKeyError, APIRateLimitError, RPAException
from src.utils.logger_config import setup_logging 
from pathlib import Path 

# --- Função Auxiliar para Geração de Nome de Arquivo Dinâmico ---
def generate_dynamic_filename(base_name: str, extension: str) -> str:
    """
    Gera um nome de arquivo dinâmico com timestamp (ANO-MES-DIA_HORA).
    Ex: 'outputs/2025-10-24_12-30-00_resultados_shopping.xlsx'
    """
    timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    return f"outputs/{timestamp}_{base_name}.{extension}"


# --- Função Principal ---

def main():
    """
    Função principal que orquestra a extração, o salvamento, 
    a ordenação e a impressão dos dados.
    """
    
    # 1. Configuração Inicial e Geração de Nome de Arquivo
    output_excel_path = generate_dynamic_filename(
        base_name="resultados_shopping",
        extension="xlsx"
    )
    
    # Configurar o sistema de logging (logs/ANO/MES/dia_hora.log)
    setup_logging() 
    logger = logging.getLogger('RPA_Main') 
    
    logger.info("--- INÍCIO DO PROCESSO RPA DE EXTRAÇÃO DE GOOGLE SHOPPING ---")
    
    # Validação da Chave
    if not SERPAPI_KEY or SERPAPI_KEY == "preenchido":
        logger.critical("FATAL: Chave de API inválida ou não preenchida. Verifique o arquivo .env.")
        return

    try:
        # 2. Extração de Dados (Requisito 1, 2 e 3)
        logger.info(f"Iniciando busca por: '{SEARCH_QUERY}'...")
        dados_compras = get_shopping_results(
            query=SEARCH_QUERY,
            api_key=SERPAPI_KEY,
            base_params=SERPAPI_SHOPPING_PARAMS,
            url=SERPAPI_URL,
        )

        # 3. Processamento e Saída de Dados
        if dados_compras:
            logger.info(f"Total de {len(dados_compras)} itens extraídos. Salvando em Excel: {output_excel_path}")
            
            # Requisito 4: Armazenar em Planilha (Cria o arquivo Excel com os nomes das imagens)
            save_to_excel(dados_compras, output_excel_path)
            
            # Requisito 5: Download de Imagens (Salva as imagens e retorna o caminho da pasta)
            image_base_dir: Path = download_images(dados_compras) 
            
            # >>> PASSO NOVO: FORMATAR EXCEL E INSERIR IMAGENS <<<
            if image_base_dir:
                logger.info("Iniciando formatação da planilha e inserção de imagens...")
                format_excel_and_insert_images(output_excel_path, image_base_dir) # CHAMA A NOVA FUNÇÃO

            # Requisito 6: Ler, Ordenar e Imprimir
            logger.info("Lendo e ordenando resultados do Excel...")
            read_and_sort_excel(output_excel_path)
            
        else:
            logger.warning("Processo concluído, mas nenhum dado válido foi extraído. (Verifique se a busca tem resultados.)")
            
    # --- Bloco de Tratamento de Exceções Completo ---
    
    except APIKeyError as e:
        logger.critical(f"FALHA CRÍTICA (Autenticação): Erro de chave de API. {e}", exc_info=True)
        
    except APIRateLimitError as e:
        logger.error(f"FALHA DE NEGÓCIO: Limite de Requisições Excedido. {e}", exc_info=True)
        
    except RPAException as e:
        logger.error(f"FALHA NO PROCESSO: Ocorreu um erro não recuperável na extração. {e}", exc_info=True)

    except Exception as e:
        logger.critical(f"FALHA INESPERADA (Sistema): Ocorreu um erro não tratado no sistema. {e}", exc_info=True) 

    finally:
        logger.info("--- FIM DO PROCESSO ---")

if __name__ == "__main__":
    main()