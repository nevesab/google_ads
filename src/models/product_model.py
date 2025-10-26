from pydantic import BaseModel, Field, HttpUrl, ConfigDict
from typing import Optional, Dict, Any

class ProductModel(BaseModel):
    """
    Modelo Pydantic para validar e estruturar os dados de um produto 
    recebido da API (SerpApi).
    """
    # Mapeamento do Core
    title: str = Field(..., alias="Título", description="Nome completo do produto.")
    source: str = Field(..., alias="Vendedor", description="Loja que vende o produto.")
    price: str = Field(..., alias="Preço", description="Preço formatado como string.")
    
    product_page_url: Optional[HttpUrl] = Field(None, alias="Link do Produto", description="URL para o produto na loja.")
    
    # Colunas de ordenação e imagem
    extracted_price: Optional[float] = Field(None, alias="Preço Numérico (R$)", description="Preço extraído como valor numérico.")
    thumbnail: Optional[HttpUrl] = Field(None, alias="Link da Imagem", description="URL da imagem miniatura.")
    
    # Mapeamento dos campos de avaliação
    rating: Optional[float] = Field(None, alias="Avaliação") 
    reviews: Optional[int] = Field(None, alias="Número de Avaliações") 
    
    # Configuração Pydantic V2
    model_config = ConfigDict(
        validate_by_name=True,
        populate_by_name=True,
        extra='ignore' 
    )

    def to_dict(self) -> Dict[str, Any]:
        """
        Converte o modelo para um dicionário, garantindo que o link seja serializado 
        como string e que a chave 'Link do Produto' sempre exista no dicionário.
        """
        # Faz o dump com os aliases, mas inclui campos None
        data = self.model_dump(by_alias=True) 
        
        link_key = 'Link do Produto'
        
        # 1. Garante que a URL (HttpUrl) seja serializada como string
        if data.get(link_key) is not None:
            # Converte o objeto HttpUrl (se não for None) para string
            data[link_key] = str(data[link_key])
        else:
            # 2. SE o valor for None, forçamos a chave a existir com string vazia.
            data[link_key] = '' 
            
        return data