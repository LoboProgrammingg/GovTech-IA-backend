# Configurações do Pipeline - API Documentation

## Visão Geral

Este endpoint permite gerenciar as configurações do pipeline de IA, incluindo modelo, temperatura, tokens de saída e orçamento de pensamento. As configurações são persistidas no banco de dados e sincronizadas automaticamente com o `config_manager.py`.

## Endpoints Disponíveis

### 1. Listar Configurações

**GET** `/api/v1/pipeline-configs/`

Lista todas as configurações do pipeline armazenadas no banco de dados.

#### Resposta

```json
{
  "status": "success",
  "message": "Configurações de 2 pipelines encontradas",
  "data": [
    {
      "id": 1,
      "pipeline_type": "multi_vectorstore",
      "model": "gemini-2.5-pro",
      "temperature": 0.2,
      "max_output_tokens": 65536,
      "thinking_budget": 2000,
      "is_active": true,
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-01-15T10:00:00Z",
      "created_by": "admin",
      "updated_by": null
    }
  ]
}
```

### 2. Obter Configuração Específica

**GET** `/api/v1/pipeline-configs/{pipeline_type}`

Retorna a configuração de um pipeline específico.

#### Parâmetros

- `pipeline_type` (string): Tipo do pipeline (ex: "multi_vectorstore")

#### Resposta

```json
{
  "status": "success",
  "message": "Configuração do pipeline 'multi_vectorstore' encontrada",
  "data": {
    "id": 1,
    "pipeline_type": "multi_vectorstore",
    "model": "gemini-2.5-pro",
    "temperature": 0.2,
    "max_output_tokens": 65536,
    "thinking_budget": 2000,
    "is_active": true,
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z",
    "created_by": "admin",
    "updated_by": null
  }
}
```

### 3. Criar Nova Configuração

**POST** `/api/v1/pipeline-configs/`

Cria uma nova configuração do pipeline.

#### Corpo da Requisição

```json
{
  "pipeline_type": "multi_vectorstore",
  "model": "gemini-2.5-pro",
  "temperature": 0.2,
  "max_output_tokens": 65536,
  "thinking_budget": 2000
}
```

#### Parâmetros

- `pipeline_type` (string, obrigatório): Tipo do pipeline
- `model` (string, obrigatório): Modelo de IA a ser usado
- `temperature` (float, obrigatório): Temperatura do modelo (0.0-2.0)
- `max_output_tokens` (integer, obrigatório): Máximo de tokens de saída (1-100000)
- `thinking_budget` (integer, obrigatório): Orçamento de pensamento (1-10000)

#### Resposta

```json
{
  "status": "success",
  "message": "Configuração do pipeline 'multi_vectorstore' criada com sucesso",
  "data": {
    "id": 1,
    "pipeline_type": "multi_vectorstore",
    "model": "gemini-2.5-pro",
    "temperature": 0.2,
    "max_output_tokens": 65536,
    "thinking_budget": 2000,
    "is_active": true,
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": null,
    "created_by": "admin",
    "updated_by": null
  }
}
```

### 4. Atualizar Configuração

**PUT** `/api/v1/pipeline-configs/{pipeline_type}`

Atualiza a configuração de um pipeline específico.

#### Parâmetros da URL

- `pipeline_type` (string): Tipo do pipeline

#### Corpo da Requisição

```json
{
  "model": "gemini-2.0-pro",
  "temperature": 0.3,
  "max_output_tokens": 32768,
  "thinking_budget": 1500,
  "is_active": true
}
```

#### Parâmetros (todos opcionais)

- `model` (string): Modelo de IA a ser usado
- `temperature` (float): Temperatura do modelo (0.0-2.0)
- `max_output_tokens` (integer): Máximo de tokens de saída (1-100000)
- `thinking_budget` (integer): Orçamento de pensamento (1-10000)
- `is_active` (boolean): Se a configuração está ativa

#### Resposta

```json
{
  "status": "success",
  "message": "Configuração do pipeline 'multi_vectorstore' atualizada com sucesso",
  "data": {
    "id": 1,
    "pipeline_type": "multi_vectorstore",
    "model": "gemini-2.0-pro",
    "temperature": 0.3,
    "max_output_tokens": 32768,
    "thinking_budget": 1500,
    "is_active": true,
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T11:00:00Z",
    "created_by": "admin",
    "updated_by": "admin"
  },
  "updated_fields": ["model", "temperature", "max_output_tokens", "thinking_budget"]
}
```

### 5. Desativar Configuração

**DELETE** `/api/v1/pipeline-configs/{pipeline_type}`

Desativa uma configuração do pipeline (soft delete).

#### Parâmetros

- `pipeline_type` (string): Tipo do pipeline

#### Resposta

- **Status**: 204 No Content

### 6. Sincronizar Configurações

**POST** `/api/v1/pipeline-configs/sync`

Sincroniza as configurações do banco de dados com o `config_manager.py`.

#### Resposta

```json
{
  "status": "success",
  "message": "Configurações de 2 pipelines sincronizadas",
  "data": {
    "multi_vectorstore": {
      "model": "gemini-2.5-pro",
      "temperature": 0.2,
      "max_output_tokens": 65536,
      "thinking_budget": 2000
    }
  }
}
```

### 7. Resetar Configurações

**POST** `/api/v1/pipeline-configs/reset`

Reseta todas as configurações para os valores padrão.

#### Resposta

```json
{
  "status": "success",
  "message": "Configurações resetadas para valores padrão",
  "data": {
    "multi_vectorstore": {
      "model": "gemini-2.5-pro",
      "temperature": 0.2,
      "max_output_tokens": 65536,
      "thinking_budget": 2000
    }
  }
}
```

## Códigos de Erro

### 400 Bad Request
- Nenhum campo foi fornecido para atualização
- Dados inválidos nos parâmetros

### 404 Not Found
- Configuração para pipeline não encontrada

### 409 Conflict
- Configuração para pipeline já existe

### 500 Internal Server Error
- Erro interno do servidor

## Autenticação

Todos os endpoints requerem autenticação via Bearer Token (JWT).

## Exemplos de Uso

### Exemplo 1: Criar Configuração

```bash
curl -X POST "http://localhost:8000/api/v1/pipeline-configs/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "pipeline_type": "multi_vectorstore",
    "model": "gemini-2.5-pro",
    "temperature": 0.2,
    "max_output_tokens": 65536,
    "thinking_budget": 2000
  }'
```

### Exemplo 2: Atualizar Temperatura

```bash
curl -X PUT "http://localhost:8000/api/v1/pipeline-configs/multi_vectorstore" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "temperature": 0.5
  }'
```

### Exemplo 3: Listar Configurações

```bash
curl -X GET "http://localhost:8000/api/v1/pipeline-configs/" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Sincronização Automática

Quando uma configuração é criada ou atualizada via API:

1. Os dados são salvos no banco de dados
2. A configuração é automaticamente sincronizada com o `config_manager.py`
3. As mudanças são aplicadas imediatamente no sistema

## Validações

- **Temperature**: Deve estar entre 0.0 e 2.0
- **Max Output Tokens**: Deve estar entre 1 e 100000
- **Thinking Budget**: Deve estar entre 1 e 10000
- **Pipeline Type**: Deve ser único no sistema
- **Model**: Deve ser um modelo válido suportado

## Logs

Todas as operações são logadas com:
- Usuário que executou a ação
- Timestamp da operação
- Detalhes da configuração alterada
- Status da operação

## Considerações para Docker

Como o projeto roda em Docker:

1. As configurações são persistidas no volume do banco de dados
2. A sincronização funciona dentro do container
3. As mudanças são aplicadas sem necessidade de restart
4. O `config_manager.py` é atualizado em tempo real
