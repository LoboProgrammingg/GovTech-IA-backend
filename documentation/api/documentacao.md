# Documentação da API - IA-MARKDOWN

## 🌐 Visão Geral da API

A API do IA-MARKDOWN é construída com FastAPI e fornece endpoints RESTful para interação com o sistema de Inteligência Artificial.

## 🏗️ Arquitetura da API

### Stack Tecnológica
- **FastAPI**: Framework web de alta performance
- **Pydantic**: Validação de dados e serialização
- **SQLAlchemy**: ORM para banco de dados
- **Alembic**: Migrações de banco
- **Keycloak**: Autenticação e autorização
- **Redis**: Cache e rate limiting

### Estrutura da API
```
src/api/
├── main.py              # Aplicação principal
├── dependencies.py      # Dependências FastAPI
├── security.py          # Segurança e autenticação
├── database.py          # Configuração do banco
├── models.py            # Modelos SQLAlchemy
├── responses.py         # Respostas padronizadas
├── settings.py          # Configurações da API
├── routers/             # Endpoints organizados
├── schemas/             # Modelos Pydantic
├── crud/                # Operações de banco
└── utils/               # Utilitários
```

## 🔐 Autenticação e Autorização

### Keycloak Integration
A API utiliza Keycloak para autenticação OAuth2/OpenID Connect.

#### Fluxo de Autenticação:
```mermaid
graph TD
    A[Cliente] --> B[Login Keycloak]
    B --> C[Token JWT]
    C --> D[API Request]
    D --> E[Token Validation]
    E --> F[Authorization]
    F --> G[API Response]
```

#### Headers Necessários:
```bash
Authorization: Bearer <jwt_token>
Content-Type: application/json
```

## 📊 Endpoints Principais

### 1. Health Check
```http
GET /health
```
**Resposta:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z",
  "version": "3.0.0"
}
```

### 2. Chat
```http
POST /chat/multi
Content-Type: application/json

{
  "pergunta": "Me envie um relatório completo da UGGOV",
  "session_id": "teste123"
}
```

**Resposta:**
```json
{
  "response": "A estrutura organizacional inclui...",
  "context_id": "generated_context_id",
  "sources": [
    {
      "title": "Estrutura Organizacional",
      "content": "Trecho relevante...",
      "score": 0.95
    }
  ],
  "metadata": {
    "processing_time": 1.2,
    "tokens_used": 150
  }
}
```

### 3. Documentos
```http
POST /documents/upload
Content-Type: multipart/form-data

file: <arquivo_markdown>
collection: "estrutura_processos"
```

### 4. Pipelines
```http
GET /pipelines
```
**Resposta:**
```json
{
  "pipelines": [
    {
      "id": "default",
      "name": "Pipeline Padrão",
      "description": "Pipeline para processamento geral",
      "retriever": "default_retriever",
      "llm": "gemini"
    }
  ]
}
```

## 🔧 Configuração da API

### Variáveis de Ambiente
```bash
# Configurações da API
ENVIRONMENT=development
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000

# Rate Limiting
RATE_LIMIT_PER_MINUTE=100
RATE_LIMIT_PER_HOUR=1000

# Logging
LOG_LEVEL=INFO
```

### Configuração de CORS
```python
# Configuração CORS para desenvolvimento
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8000",
    "http://127.0.0.1:3000"
]
```

## 📝 Schemas da API

### Chat Request
```python
class ChatRequest(BaseModel):
    message: str
    context_id: Optional[str] = None
    pipeline: str = "default"
    max_tokens: Optional[int] = 1000
    temperature: Optional[float] = 0.7
```

### Chat Response
```python
class ChatResponse(BaseModel):
    response: str
    context_id: str
    sources: List[Source]
    metadata: ChatMetadata
```

### Document Upload
```python
class DocumentUpload(BaseModel):
    collection: str
    metadata: Optional[Dict[str, Any]] = None
```

## 🔄 Rate Limiting

### Configuração
- **Por minuto**: 100 requisições
- **Por hora**: 1000 requisições
- **Por usuário**: Baseado no token JWT

### Headers de Rate Limiting
```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1640995200
```

## 📊 Logging e Monitoramento

### Logs Estruturados
```json
{
  "timestamp": "2024-01-01T00:00:00Z",
  "level": "INFO",
  "message": "Chat request processed",
  "user_id": "user123",
  "request_id": "req456",
  "processing_time": 1.2,
  "endpoint": "/chat"
}
```

### Métricas Disponíveis
- **Request/Response times**
- **Error rates**
- **User activity**
- **Resource usage**

## 🧪 Testes da API

### Testes Automatizados
```bash
# Executar todos os testes
poetry run pytest tests/test_api.py

# Testes específicos
poetry run pytest tests/test_api.py::test_chat_endpoint

# Testes com coverage
poetry run pytest --cov=src/api
```

### Exemplo de Teste
```python
def test_chat_endpoint():
    response = client.post("/chat", json={
        "message": "Test message",
        "pipeline": "default"
    })
    assert response.status_code == 200
    assert "response" in response.json()
```

## 🔍 Debugging e Troubleshooting

### Logs de Debug
```bash
# Habilitar logs detalhados
LOG_LEVEL=DEBUG

# Ver logs em tempo real
tail -f logs/api.log
```

### Health Checks Detalhados
```http
GET /health/detailed
```
**Resposta:**
```json
{
  "status": "healthy",
  "database": "connected",
  "redis": "connected",
  "keycloak": "connected",
  "vectorstore": "connected",
  "gemini": "connected"
}
```

## 📚 Documentação Interativa

### Swagger UI
Acesse a documentação interativa em:
```
http://localhost:8000/docs
```

### ReDoc
Documentação alternativa em:
```
http://localhost:8000/redoc
```

## 🔒 Segurança

### Validação de Entrada
- **Pydantic**: Validação automática de schemas
- **Sanitização**: Limpeza de dados de entrada
- **Type checking**: Verificação de tipos

### Autenticação
- **JWT Tokens**: Tokens seguros e temporários
- **Role-based Access**: Controle granular de acesso
- **Audit Logging**: Logs de auditoria completos

### Rate Limiting
- **Por usuário**: Limites individuais
- **Por IP**: Proteção contra abuso
- **Flexível**: Configurável por endpoint

## 🚀 Performance

### Otimizações
- **Async/await**: Processamento assíncrono
- **Connection pooling**: Pool de conexões otimizado
- **Caching**: Cache Redis para respostas
- **Compression**: Compressão de respostas

### Métricas de Performance
- **Response time**: < 200ms para requests simples
- **Throughput**: 1000+ requests/segundo
- **Memory usage**: < 512MB por instância
- **CPU usage**: < 50% em carga normal

## 🔧 Configuração de Desenvolvimento

### Ambiente Local
```bash
# Iniciar servidor de desenvolvimento
.\dev.bat dev

# Acessar API
curl http://localhost:8000/health

# Documentação
http://localhost:8000/docs
```

### Variáveis de Desenvolvimento
```bash
# .env para desenvolvimento
ENVIRONMENT=development
LOG_LEVEL=DEBUG
CORS_ALLOWED_ORIGINS=http://localhost:3000
```

## 📈 Monitoramento

### Health Checks
- **Liveness**: `/health`
- **Readiness**: `/health/ready`
- **Detailed**: `/health/detailed`

### Métricas
- **Prometheus**: `/metrics`
- **Custom metrics**: Endpoints específicos
- **Business metrics**: KPIs customizados

---

Esta documentação fornece uma visão completa da API do IA-MARKDOWN, incluindo endpoints, configuração, segurança e monitoramento. 