import pytest
import requests_mock
import time # Adicionado para corrigir um possível erro de 'time' não definido se você rodar o scraper isolado
from src.core.scraper import get_shopping_results # Não precisamos mais importar MAX_RETRIES daqui
from src.utils.constants import SERPAPI_URL, SERPAPI_SHOPPING_PARAMS
from src.utils.exceptions import APIKeyError, APIRateLimitError, ExtractionError, RPAException

# Resposta JSON simulada com dados válidos, usando as chaves DA API (title, source, price)
MOCK_API_SUCCESS_RESPONSE = {
    "search_parameters": {"q": "Geladeira", "engine": "google_shopping"},
    "shopping_results": [
        {
            "title": "Geladeira Teste 1",
            "price": "R$ 1.500,00",
            "extracted_price": 1500.00,
            "source": "Loja Mock",
            "link": "https://lojamock.com/geladeira1",
            "thumbnail": "https://img.mock/geladeira1.jpg",
            "rating": 4.5,
            "reviews": 100
        },
        {
            "title": "Geladeira Teste 2",
            "price": "R$ 2.000,00",
            "extracted_price": 2000.00,
            "source": "Loja Mock",
            "link": "https://lojamock.com/geladeira2",
            "thumbnail": "https://img.mock/geladeira2.jpg",
            "rating": None,
            "reviews": 50
        }
    ]
}

# ----------------- FIXTURES -----------------
@pytest.fixture
def valid_api_key():
    return "TEST_API_KEY_VALID"

# ----------------- TESTES -----------------

def test_api_success_and_pydantic_validation(valid_api_key):
    """ Testa se a função retorna dados corretamente e se a validação Pydantic funciona. """
    with requests_mock.Mocker() as m:
        # Simula uma resposta de sucesso da API
        m.get(SERPAPI_URL, json=MOCK_API_SUCCESS_RESPONSE, status_code=200)

        results = get_shopping_results(
            query="Geladeira",
            api_key=valid_api_key,
            base_params=SERPAPI_SHOPPING_PARAMS,
            url=SERPAPI_URL
        )

        assert isinstance(results, list)
        assert len(results) == 2 # ESTE ASSERT DEVE PASSAR AGORA

        # Verifica se o Pydantic formatou corretamente o nome da chave (o alias)
        assert "Preço Numérico (R$)" in results[0] 
        assert results[0]["Preço Numérico (R$)"] == 1500.00


def test_invalid_api_key_401():
    """ Testa se a função LANÇA APIKeyError para chave de API inválida (Erro 401). """
    with requests_mock.Mocker() as m:
        # Simula erro de autorização
        m.get(SERPAPI_URL, status_code=401, json={"error": "API Key is invalid."})

        # CORREÇÃO: Espera-se que a exceção customizada seja lançada
        with pytest.raises(APIKeyError):
            get_shopping_results(
                query="Geladeira",
                api_key="INVALID_KEY",
                base_params=SERPAPI_SHOPPING_PARAMS,
                url=SERPAPI_URL
            )


def test_api_retry_on_server_error_500(valid_api_key, monkeypatch):
    """ Testa se a lógica de retry funciona em caso de falha temporária do servidor (Erro 503). """
    
    # Mocking time.sleep para evitar que o teste demore 7 segundos (2+5)
    def mock_sleep(seconds):
        pass
    monkeypatch.setattr(time, "sleep", mock_sleep)

    with requests_mock.Mocker() as m:
        # 1ª e 2ª falham (503 - Internal Server Error), 3ª tem sucesso
        m.get(SERPAPI_URL, [
            {"status_code": 503},
            {"status_code": 503},
            {"json": MOCK_API_SUCCESS_RESPONSE, "status_code": 200}
        ])

        results = get_shopping_results(
            query="Geladeira",
            api_key=valid_api_key,
            base_params=SERPAPI_SHOPPING_PARAMS,
            url=SERPAPI_URL
        )

        assert m.call_count == 3 # Garante que três chamadas foram feitas (retry)
        assert len(results) == 2 # ESTE ASSERT DEVE PASSAR AGORA