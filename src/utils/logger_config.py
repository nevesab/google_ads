import logging
import os
from datetime import datetime
from pathlib import Path

def get_log_file_path(base_log_dir: str = 'logs') -> Path:
    """
    Gera o caminho completo do arquivo de log na estrutura logs/ANO/MES/dia_hora.log, 
    garantindo que as pastas existam. (Estrutura de Log solicitada)
    """
    LOG_DIR = Path(base_log_dir) 
    today = datetime.now()
    YEAR_MONTH_PATH = today.strftime('%Y/%m') # Ex: '2025/10'
    LOG_FOLDER = LOG_DIR / YEAR_MONTH_PATH

    # Nome do arquivo com data e hora completas
    FILENAME = today.strftime('%Y-%m-%d_%H-%M-%S') + '_rpa_execution.log'

    LOG_FOLDER.mkdir(parents=True, exist_ok=True)

    return LOG_FOLDER / FILENAME


def setup_logging():
    """
    Configura o logger principal da aplicação.
    """
    
    log_path = get_log_file_path()

    root_logger = logging.getLogger()
    if root_logger.handlers:
        root_logger.handlers.clear()

    # Configuração básica usando basicConfig com os handlers
    logging.basicConfig(
        level=logging.INFO, 
        format='%(asctime)s - %(levelname)s - %(name)s - %(message)s', 
        handlers=[
            # FileHandler: Usa o caminho dinâmico logs/ANO/MES/dia_hora.log
            logging.FileHandler(log_path, mode='a', encoding='utf-8'),
            # StreamHandler: Para o console
            logging.StreamHandler()
        ]
    )
    
    # Define o logger principal
    logging.getLogger('RPA_Main').setLevel(logging.INFO)
    logging.getLogger('RPA_Scraper').setLevel(logging.INFO)