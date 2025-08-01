# Implementação da Busca Web

## Visão Geral

Este documento descreve a implementação do sistema de busca web no IA-MARKDOWN, que permite realizar pesquisas na internet e integrar os resultados com o sistema de IA.

## Arquitetura

### Componentes Principais

1. **Web Search Tool** (`src/ai/tools/web_search.py`)
2. **Configuração** (`src/ai/tools/config.py`)
3. **Integração com LangChain**

### Fluxo de Processamento

```mermaid
graph TD
    A[Pergunta do Usuário] --> B[Análise de Intenção]
    B --> C{Precisa de Busca Web?}
    C -->|Sim| D[Web Search Tool]
    C -->|Não| E[Processamento Local]
    D --> F[Serper API]
    F --> G[Resultados da Web]
    G --> H[Processamento com IA]
    H --> I[Resposta Final]
    E --> I
```

## Configuração

### Variáveis de Ambiente

```bash
# Serper API Key para busca web
SERPER_API_KEY=your_api_key_here
```

### Configuração do Tool

```python
# src/ai/tools/config.py
WEB_SEARCH_CONFIG = {
    "enabled": True,
    "max_results": 5,
    "search_engine": "google",
    "timeout": 30
}
```

## Implementação

### Web Search Tool

```python
class WebSearchTool:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://google.serper.dev/search"
    
    async def search(self, query: str) -> List[Dict]:
        # Implementação da busca
        pass
```

### Integração com LangChain

```python
from langchain.tools import Tool

web_search_tool = Tool(
    name="web_search",
    description="Busca informações atualizadas na internet",
    func=web_search_tool.search
)
```

## Uso

### Exemplo de Uso

```python
# Busca simples
result = await web_search_tool.search("Python FastAPI tutorial")

# Busca com filtros
result = await web_search_tool.search(
    "latest AI developments 2024",
    max_results=10
)
```

### Resposta Típica

```json
{
    "organic": [
        {
            "title": "Resultado da Busca",
            "link": "https://example.com",
            "snippet": "Descrição do resultado..."
        }
    ],
    "total_results": 1000
}
```

## Tratamento de Erros

### Erros Comuns

1. **API Key inválida**
2. **Timeout da requisição**
3. **Rate limiting**
4. **Erro de rede**

### Estratégias de Fallback

```python
async def search_with_fallback(self, query: str):
    try:
        return await self.search(query)
    except Exception as e:
        logger.error(f"Erro na busca web: {e}")
        return self.get_cached_results(query)
```

## Performance

### Otimizações

1. **Cache de resultados**
2. **Rate limiting inteligente**
3. **Timeout configurável**
4. **Resultados paginados**

### Métricas

- **Tempo médio de resposta**: < 2s
- **Taxa de sucesso**: > 95%
- **Limite de requisições**: 100/min

## Segurança

### Considerações

1. **Validação de entrada**
2. **Sanitização de URLs**
3. **Rate limiting**
4. **Logs de auditoria**

### Implementação

```python
def validate_query(self, query: str) -> bool:
    # Validação de entrada
    if len(query) > 500:
        return False
    if any(char in query for char in ['<', '>', '"']):
        return False
    return True
```

## Testes

### Testes Unitários

```python
def test_web_search_tool():
    tool = WebSearchTool("test_key")
    result = await tool.search("test query")
    assert result is not None
    assert len(result) > 0
```

### Testes de Integração

```python
def test_web_search_integration():
    # Teste com a API real
    pass
```

## Monitoramento

### Logs

```python
logger.info(f"Web search initiated: {query}")
logger.info(f"Web search completed: {len(results)} results")
logger.error(f"Web search failed: {error}")
```

### Métricas

- **Número de buscas por dia**
- **Taxa de erro**
- **Tempo de resposta médio**
- **Resultados mais populares**

## Futuras Melhorias

1. **Múltiplos motores de busca**
2. **Busca em tempo real**
3. **Filtros avançados**
4. **Cache inteligente**
5. **Análise de sentimento dos resultados**

## Conclusão

O sistema de busca web está totalmente integrado ao IA-MARKDOWN e fornece capacidades de pesquisa atualizadas para complementar o conhecimento base do sistema. 