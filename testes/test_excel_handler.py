import logging
import pytest
import pandas as pd
import os
from src.data.excel_handler import save_to_excel

# Dados de mock para simular a saída do scraper
MOCK_DATA = [
    {"Título": "Produto A", "Preço Numérico (R$)": 100.0},
    {"Título": "Produto B", "Preço Numérico (R$)": 250.50},
]

# Usamos uma fixture para criar um caminho temporário de arquivo
@pytest.fixture
def temp_output_path(tmp_path):
    # Cria um diretório temporário para evitar bagunça no outputs/ real
    return tmp_path / "temp_test_output.xlsx"

def test_save_to_excel_success(temp_output_path):
    """ Testa se a função salva os dados em um arquivo Excel válido. """
    
    # 1. Executa a função de salvar
    save_to_excel(MOCK_DATA, str(temp_output_path))
    
    # 2. Verifica se o arquivo foi criado
    assert os.path.exists(temp_output_path)
    
    # 3. Lê o arquivo para verificar o conteúdo
    df_read = pd.read_excel(temp_output_path)
    
    # 4. Verifica se o DataFrame lido corresponde aos dados originais
    assert len(df_read) == 2
    assert df_read.iloc[0]["Título"] == "Produto A"
    assert df_read.iloc[1]["Preço Numérico (R$)"] == 250.50

def test_save_to_excel_empty_data(temp_output_path, caplog):
    """ Testa se a função lida corretamente com dados vazios. """
    
    # Captura logs para verificar a mensagem de aviso (warning)
    with caplog.at_level(logging.WARNING):
        save_to_excel([], str(temp_output_path))

    # Verifica se o arquivo NÃO foi criado
    assert not os.path.exists(temp_output_path)
    
    # Verifica se a mensagem de aviso foi registrada
    assert "Lista de dados vazia. Nenhum arquivo Excel será criado." in caplog.text