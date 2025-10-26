# google_ads — RPA Python: Extração e Análise de Anúncios do Google Shopping

> Documentação técnica

---

## Visão Geral

**google_ads** é uma automação em Python projetada para realizar pesquisas no Google Shopping (via SerpApi), extrair os anúncios retornados e produzir uma análise estruturada dos 20 primeiros resultados. O objetivo do projeto é demonstrar competência prática em RPA — arquitetura modular, tratamento de exceções, engenharia de dados leve e entrega de artefatos reutilizáveis (planilha + imagens baixadas localmente).

O projeto foi construído priorizando: **resiliência**, **manutenibilidade**, **observabilidade** e **portabilidade**.

---

## Recursos / Resultado esperado

Ao executar a automação, o usuário terá:

* Uma planilha Excel com os 20 primeiros anúncios encontrados para o termo de pesquisa configurado, contendo as colunas principais na ordem: **Título**, **Preço**, **Link do Produto**, **Vendedor** (Loja), **URL da Imagem**, entre outras colunas de suporte (necessárias para o funcionamento do RPA).
* Imagens de cada anúncio baixadas localmente em `images/YYYY/MM/DD/` com nomes slugificados a partir do título do produto.
* Impressão no console de **todos** os produtos lidos da planilha, ordenados do mais barato ao mais caro (com conversão para valor numérico para ordenação correta).
* Logs detalhados de execução para facilitar auditoria e debugging.

---

## Principais decisões de arquitetura (resumo)

1. **Extração via SerpApi (requests)**

   * Uso de uma API especializada evita os problemas de scraping direto no HTML do Google (bloqueios, CAPTCHAs, alterações de DOM constantes).
   * A estratégia é: obter dados estruturados via API (quando disponível) e manter ancoragem resiliente em caso de necessidade de fallback para parsing HTML.

2. **Modularização por camada funcional** (`src/core`, `src/data`, `src/models`, `src/utils`)

   * `core` → lógica de extração, orquestra chamadas à API e normaliza payloads.
   * `data` → responsabilidades de persistência (Excel) e manipulação de arquivos (download de imagens).
   * `models` → modelos Pydantic para validação e transformação de dados.
   * `utils` → constantes, configuração de logger e exceções customizadas.

3. **Validação com Pydantic**

   * Ajuda a garantir que o formato dos dados recebidos é o esperado antes de persistir ou processar (defensividade).

4. **Resiliência**

   * Retries exponenciais/baseline (`MAX_RETRIES`, `RETRY_DELAYS`) para lidar com falhas temporárias de rede/API.
   * Excessões customizadas (`APIKeyError`, `APIRateLimitError`, `ExtractionError`) para tratamento claro em `main.py`.

5. **Observabilidade**

   * Logging configurado por `src/utils/logger_config.py` com níveis e handlers apropriados (console + arquivo, quando configurado).

---

## Dependências e raciocínio de escolha técnica

> Abaixo está a lista de bibliotecas usadas com a justificativa técnica (por que eu, como RPA Sênior, escolhi cada uma).

* **requests**

  * Biblioteca leve e madura para chamadas HTTP. Usada para comunicar com SerpApi. Simples de testar e compatível com `requests-mock` para testes unitários.

* **python-dotenv**

  * Gerenciamento de variáveis de ambiente local (chave SERPAPI_KEY). Evita hardcode e facilita CI/CD e secrets management.

* **pandas**

  * Manipulação tabular e geração preliminar dos dados antes de exportar para Excel. Facilitador para conversões (ex.: normalizar preços para floats) e operações de ordenação.

* **openpyxl / xlsxwriter**

  * Escrever XLSX com controle fino (inserir imagens, formatação e fórmulas). `xlsxwriter` aparece no `requirements.txt` como opção para escrita eficiente; `openpyxl` é usada quando precisamos inserir imagens no arquivo Excel.

* **python-slugify**

  * Criar nomes de arquivo seguros e legíveis para imagens (evita caracteres inválidos no sistema de arquivos). Essencial para organização e busca futura.

* **pydantic**

  * Validação e documentação implícita de modelos. Ajuda a detectar anomalias de payloads antes de persistir.

* **pytest / requests-mock**

  * Suporte a testes unitários e simulação de respostas da API. Essencial para verificar parsing sem depender da SerpApi durante CI.

* **logging (std lib)**

  * Observabilidade via logs estruturados. Recomendado usar JSON-logger em ambientes de produção.

---

## Estrutura do projeto

```
google_ads/
├─ main.py
├─ requirements.txt
├─ README.md               # (este arquivo)
├─ .env.example            # Exemplo de variáveis de ambiente
├─ src/
│  ├─ core/
│  │  └─ scraper.py        # Lógica de consulta à SerpApi, retries e normalização
│  ├─ data/
│  │  ├─ excel_handler.py  # Funções para salvar/ler/formatar Excel e inserir imagens
│  │  └─ image_downloader.py# Download e organização de imagens
│  ├─ models/
│  │  └─ product_model.py  # Modelos Pydantic
│  └─ utils/
│     ├─ constants.py      # Parâmetros default e leitura de .env
│     ├─ exceptions.py     # Exceções customizadas
│     └─ logger_config.py  # Configuração de logging
└─ outputs/                 # (gerado em runtime) planilhas e logs
```

---

## Como executar

> Python 3.7 ou posterior instalado.

1. **Clone o repositório**

```bash
git clone https://github.com/nevesab/google_ads.git
cd google_ads
```

2. **Criar ambiente virtual**

```bash
python -m venv .venv
# ativa a venv
source .venv/bin/activate
# ou
.\.venv\Scripts\Activate.ps1
# ou
.\.venv\Scripts\activate.bat
# ou 
venv\Scripts\activate
```

3. **Instalar dependências**

```
pip install --upgrade pip
pip install -r requirements.txt
```

4. **Configurar variáveis de ambiente**

* Crie um .env na raiz do projeto (google_ads/.env)

```
copie e cole o conteúdo do .env.example
```

5. **Executar**

```bash
python main.py
```

---

## Próximos passos e melhorias

1. **Adicionar CLI** (argparse / click) para `--query`, `--limit`, `--output-dir`, `--no-download-images`.
2. **Implementar feature de cache** simples para evitar chamadas duplicadas em curto período (evitar rate-limit).
3. **Adicionar testes automatizados** e rodar na pipeline CI para validação de PR.
4. **Transformar imagem_downloader para async** (aiohttp) se for necessário baixar muitos arquivos em alta escala.
5. **Adicionar métricas** (tempo por etapa, percentuais de sucesso) e exportar para Prometheus/Datadog em ambientes de produção