class RPAException(Exception):
    """Exceção base para erros específicos do processo RPA."""
    def __init__(self, message, original_exception=None):
        super().__init__(message)
        self.original_exception = original_exception

# Exceções específicas para a camada de extração
class APIKeyError(RPAException):
    """Lançada quando a chave da API está ausente ou inválida (HTTP 401)."""
    pass

class APIRateLimitError(RPAException):
    """Lançada quando o limite de requisições da API é excedido (HTTP 429)."""
    pass

class ExtractionError(RPAException):
    """Lançada para erros gerais de extração que não sejam de rede/chave."""
    pass

# Exceção específica para a camada de dados/saída
class DataExportError(RPAException):
    """Lançada quando há um erro ao exportar dados para o Excel ou outro formato."""
    pass