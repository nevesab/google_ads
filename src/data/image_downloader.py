import os
import requests
import logging
from pathlib import Path
from slugify import slugify 
from datetime import datetime # Importado para criar pastas por data
from typing import List, Dict, Any

logger = logging.getLogger('RPA_Main')
# Define o diretório base para imagens
BASE_IMAGE_DIR = Path('images') 

def download_images(products: List[Dict[str, Any]]) -> Path:
    """
    Faz o download das imagens dos produtos na estrutura images/ANO/MES/DIA/
    e nomeia os arquivos com o título do produto.
    
    Args:
        products: Lista de dicionários de produtos (dados já extraídos).
        
    Returns:
        Path: O diretório onde as imagens foram salvas (necessário para o Excel).
    """
    
    # 1. Gera a estrutura de pastas baseada na data atual (ANO/MÊS/DIA)
    today = datetime.now()
    DATE_PATH = today.strftime('%Y/%m/%d') # Ex: '2025/10/24'
    DAILY_IMAGE_DIR = BASE_IMAGE_DIR / DATE_PATH

    DAILY_IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Iniciando download de imagens para: {DAILY_IMAGE_DIR}")

    for i, product in enumerate(products):
        # O modelo ProductModel deve garantir que 'Título' e 'Link da Imagem' existam
        title = product.get("Produto") or product.get("Título", f"produto_sem_titulo_{i}")
        image_url = product.get("Link da Imagem")
        
        if not image_url:
            logger.warning(f"  > Produto '{title}' não possui URL de imagem. Ignorando download.")
            continue

        try:
            # 2. Cria um nome de arquivo seguro a partir do título (slugify)
            safe_title = slugify(title, max_length=100, separator='_', word_boundary=True)
            image_filename = f"{safe_title}.jpg"
            save_path = DAILY_IMAGE_DIR / image_filename

            # 3. Faz o download do conteúdo binário da imagem
            response = requests.get(image_url, timeout=15)
            response.raise_for_status() # Lança exceção para códigos 4xx/5xx

            # 4. Salva o conteúdo no arquivo local
            with open(save_path, 'wb') as f:
                f.write(response.content)

            logger.info(f"  > Download {i+1}/{len(products)}: '{image_filename}' salvo com sucesso.")

        except requests.exceptions.RequestException as e:
            logger.error(f"  > Falha ao baixar a imagem de '{title}': {e}")
        except Exception as e:
            logger.error(f"  > Erro inesperado ao processar imagem de '{title}': {e}")
            
    logger.info("Download de todas as imagens concluído.")
    return DAILY_IMAGE_DIR