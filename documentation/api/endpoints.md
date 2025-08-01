# Endpoints da API - IA-MARKDOWN

## 📋 Visão Geral dos Endpoints

Esta documentação detalha todos os endpoints disponíveis na API do IA-MARKDOWN.

## 🔐 Autenticação

### Base URL
```
http://localhost:8000
```

### Headers Obrigatórios
```http
Authorization: Bearer <jwt_token>
Content-Type: application/json
```

## 📊 Endpoints Disponíveis

### 1. Health Check

#### GET /health
Verifica o status da API.

**Resposta:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z",
  "version": "3.0.0",
  "environment": "development"
}
```

#### GET /health/detailed
Verificação detalhada de todos os serviços.

**Resposta:**
```json
{
  "status": "healthy",
  "services": {
    "database": "connected",
    "redis": "connected",
    "keycloak": "connected",
    "vectorstore": "connected",
    "gemini": "connected"
  },
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### 2. Chat

#### POST /chat
Processa mensagens de chat com IA.

**Request Body:**
```json
{
  "message": "Qual é a estrutura organizacional?",
  "context_id": "optional_context_id",
  "pipeline": "default",
  "max_tokens": 1000,
  "temperature": 0.7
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
      "content": "Trecho relevante do documento...",
      "score": 0.95,
      "collection": "estrutura_processos"
    }
  ],
  "metadata": {
    "processing_time": 1.2,
    "tokens_used": 150,
    "pipeline": "default"
  }
}
```

#### POST /chat/stream
Chat com resposta em streaming.

**Request Body:**
```json
{
  "message": "Explique a estrutura organizacional",
  "context_id": "optional_context_id",
  "pipeline": "default"
}
```

**Resposta (Stream):**
```json
{
  "type": "chunk",
  "content": "A estrutura organizacional...",
  "context_id": "generated_context_id"
}
```

### 3. Contextos

#### GET /contexts
Lista contextos do usuário.

**Resposta:**
```json
{
  "contexts": [
    {
      "id": "ctx_123",
      "title": "Conversa sobre estrutura",
      "created_at": "2024-01-01T00:00:00Z",
      "message_count": 5
    }
  ]
}
```

#### GET /contexts/{context_id}
Obtém detalhes de um contexto específico.

**Resposta:**
```json
{
  "id": "ctx_123",
  "title": "Conversa sobre estrutura",
  "messages": [
    {
      "role": "user",
      "content": "Qual é a estrutura?",
      "timestamp": "2024-01-01T00:00:00Z"
    },
    {
      "role": "assistant",
      "content": "A estrutura inclui...",
      "timestamp": "2024-01-01T00:00:01Z"
    }
  ],
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### DELETE /contexts/{context_id}
Remove um contexto.

**Resposta:**
```json
{
  "message": "Contexto removido com sucesso"
}
```

### 4. Documentos

#### POST /documents/upload
Upload de documentos para processamento.

**Request (multipart/form-data):**
```
file: <arquivo_markdown>
collection: "estrutura_processos"
metadata: {"source": "manual", "category": "organizational"}
```

**Resposta:**
```json
{
  "id": "doc_456",
  "filename": "estrutura.md",
  "collection": "estrutura_processos",
  "status": "processing",
  "chunks_created": 15,
  "processing_time": 2.5
}
```

#### GET /documents
Lista documentos processados.

**Query Parameters:**
- `collection`: Filtro por coleção
- `status`: Filtro por status
- `limit`: Limite de resultados
- `offset`: Offset para paginação

**Resposta:**
```json
{
  "documents": [
    {
      "id": "doc_456",
      "filename": "estrutura.md",
      "collection": "estrutura_processos",
      "status": "processed",
      "chunks_count": 15,
      "uploaded_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 25,
  "limit": 10,
  "offset": 0
}
```

#### GET /documents/{document_id}
Obtém detalhes de um documento.

**Resposta:**
```json
{
  "id": "doc_456",
  "filename": "estrutura.md",
  "collection": "estrutura_processos",
  "status": "processed",
  "chunks": [
    {
      "id": "chunk_1",
      "content": "Trecho do documento...",
      "metadata": {"section": "introduction"}
    }
  ],
  "metadata": {
    "source": "manual",
    "category": "organizational"
  },
  "uploaded_at": "2024-01-01T00:00:00Z"
}
```

### 5. Pipelines

#### GET /pipelines
Lista pipelines disponíveis.

**Resposta:**
```json
{
  "pipelines": [
    {
      "id": "default",
      "name": "Pipeline Padrão",
      "description": "Pipeline para processamento geral",
      "retriever": "default_retriever",
      "llm": "gemini",
      "memory": true,
      "config": {
        "max_tokens": 1000,
        "temperature": 0.7
      }
    }
  ]
}
```

#### GET /pipelines/{pipeline_id}
Obtém detalhes de um pipeline específico.

**Resposta:**
```json
{
  "id": "default",
  "name": "Pipeline Padrão",
  "description": "Pipeline para processamento geral",
  "retriever": {
    "id": "default_retriever",
    "type": "pgvector",
    "collection": "default",
    "k": 5,
    "similarity_threshold": 0.7
  },
  "llm": {
    "provider": "gemini",
    "model": "gemini-pro",
    "config": {
      "max_tokens": 1000,
      "temperature": 0.7
    }
  },
  "memory": {
    "enabled": true,
    "max_tokens": 2000
  }
}
```

### 6. Retrievers

#### GET /retrievers
Lista retrievers configurados.

**Resposta:**
```json
{
  "retrievers": [
    {
      "id": "default_retriever",
      "name": "Retriever Padrão",
      "type": "pgvector",
      "collection": "default",
      "config": {
        "k": 5,
        "similarity_threshold": 0.7
      }
    }
  ]
}
```

#### GET /retrievers/{retriever_id}
Obtém detalhes de um retriever específico.

**Resposta:**
```json
{
  "id": "default_retriever",
  "name": "Retriever Padrão",
  "type": "pgvector",
  "collection": "default",
  "config": {
    "k": 5,
    "similarity_threshold": 0.7,
    "search_type": "similarity"
  },
  "stats": {
    "total_documents": 150,
    "total_chunks": 2500,
    "last_updated": "2024-01-01T00:00:00Z"
  }
}
```

### 7. Prompts

#### GET /prompts
Lista prompts disponíveis.

**Resposta:**
```json
{
  "prompts": [
    {
      "id": "default_prompt",
      "name": "Prompt Padrão",
      "description": "Prompt para respostas gerais",
      "template": "Você é um assistente útil...",
      "variables": ["context", "question"]
    }
  ]
}
```

#### GET /prompts/{prompt_id}
Obtém detalhes de um prompt específico.

**Resposta:**
```json
{
  "id": "default_prompt",
  "name": "Prompt Padrão",
  "description": "Prompt para respostas gerais",
  "template": "Você é um assistente útil. Use o contexto fornecido para responder à pergunta: {question}\n\nContexto: {context}",
  "variables": ["context", "question"],
  "created_at": "2024-01-01T00:00:00Z"
}
```

### 8. Templates

#### GET /templates
Lista templates disponíveis.

**Resposta:**
```json
{
  "templates": [
    {
      "id": "response_template",
      "name": "Template de Resposta",
      "description": "Template para formatação de respostas",
      "content": "Resposta: {response}\n\nFontes: {sources}"
    }
  ]
}
```

### 9. Ferramentas

#### GET /tools
Lista ferramentas disponíveis.

**Resposta:**
```json
{
  "tools": [
    {
      "id": "web_search",
      "name": "Busca Web",
      "description": "Busca informações atualizadas na internet",
      "enabled": true,
      "config": {
        "max_results": 5,
        "timeout": 30
      }
    }
  ]
}
```

#### POST /tools/web_search
Executa busca web.

**Request Body:**
```json
{
  "query": "estrutura organizacional MTI",
  "max_results": 5
}
```

**Resposta:**
```json
{
  "results": [
    {
      "title": "Estrutura Organizacional MTI",
      "url": "https://example.com",
      "snippet": "Descrição do resultado...",
      "score": 0.95
    }
  ],
  "total_results": 1000
}
```

### 10. Sistema

#### GET /system/info
Informações do sistema.

**Resposta:**
```json
{
  "version": "3.0.0",
  "environment": "development",
  "uptime": 3600,
  "memory_usage": "512MB",
  "cpu_usage": "25%",
  "active_connections": 5
}
```

#### GET /system/stats
Estatísticas do sistema.

**Resposta:**
```json
{
  "requests": {
    "total": 1500,
    "successful": 1450,
    "failed": 50,
    "avg_response_time": 1.2
  },
  "vectorstore": {
    "collections": 10,
    "total_documents": 1500,
    "total_chunks": 25000
  },
  "users": {
    "active": 25,
    "total": 100
  }
}
```

### 11. Usuários

#### GET /users/me
Informações do usuário atual.

**Resposta:**
```json
{
  "id": "user_123",
  "username": "john.doe",
  "email": "john.doe@example.com",
  "roles": ["user"],
  "created_at": "2024-01-01T00:00:00Z",
  "last_login": "2024-01-01T12:00:00Z"
}
```

#### GET /users
Lista usuários (apenas admin).

**Resposta:**
```json
{
  "users": [
    {
      "id": "user_123",
      "username": "john.doe",
      "email": "john.doe@example.com",
      "roles": ["user"],
      "status": "active",
      "created_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

## 🔄 Códigos de Status

### Sucesso
- **200**: OK - Requisição bem-sucedida
- **201**: Created - Recurso criado
- **204**: No Content - Requisição bem-sucedida sem conteúdo

### Erro do Cliente
- **400**: Bad Request - Dados inválidos
- **401**: Unauthorized - Autenticação necessária
- **403**: Forbidden - Acesso negado
- **404**: Not Found - Recurso não encontrado
- **422**: Unprocessable Entity - Validação falhou
- **429**: Too Many Requests - Rate limit excedido

### Erro do Servidor
- **500**: Internal Server Error - Erro interno
- **502**: Bad Gateway - Erro de gateway
- **503**: Service Unavailable - Serviço indisponível

## 📝 Exemplos de Uso

### Exemplo de Chat
```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Qual é a estrutura organizacional?",
    "pipeline": "default"
  }'
```

### Exemplo de Upload
```bash
curl -X POST "http://localhost:8000/documents/upload" \
  -H "Authorization: Bearer <token>" \
  -F "file=@documento.md" \
  -F "collection=estrutura_processos"
```

### Exemplo de Health Check
```bash
curl -X GET "http://localhost:8000/health" \
  -H "Authorization: Bearer <token>"
```

## 🔒 Segurança

### Autenticação
Todos os endpoints (exceto `/health`) requerem autenticação via JWT token.

### Rate Limiting
- **100 requests/minuto** por usuário
- **1000 requests/hora** por usuário
- Headers de rate limiting incluídos nas respostas

### Validação
- Todos os inputs são validados via Pydantic
- Sanitização automática de dados
- Proteção contra injection attacks

---

Esta documentação fornece uma referência completa de todos os endpoints disponíveis na API do IA-MARKDOWN. 