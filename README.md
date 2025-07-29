# IA-MARKDOWN API

## 📋 Visão Geral

API FastAPI para processamento de documentos Markdown com IA, utilizando PostgreSQL com PGVector para armazenamento de embeddings.

## 🚀 Configuração e Deploy

### Pré-requisitos

- Docker e Docker Compose
- Python 3.11+
- PostgreSQL com extensão PGVector

### 1. Configuração Inicial

#### 1.1 Criar arquivo .env
```bash
# Copiar o template
cp env.example .env

# Ou criar manualmente com as configurações:
APP_NAME=IA-MARKDOWN API
APP_VERSION=1.0.0
ENVIRONMENT=development
DEBUG=true
HOST=0.0.0.0
PORT=8000
RELOAD=true

# Segurança
SECRET_KEY=dev-secret-key-change-in-production
ACCESS_TOKEN_SECRET_KEY=dev-access-secret-key-change-in-production
REFRESH_TOKEN_SECRET_KEY=dev-refresh-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_MINUTES=10080

# LangSmith
LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_API_KEY=sua_langsmith_api_key_aqui
LANGSMITH_PROJECT=TESTE-DOCKER-FASTAPI

# Banco de dados
DATABASE_URL=postgresql+asyncpg://api_user:api_ia_mti@db:5432/ia_vector_db

# APIs
GEMINI_API_KEY=sua_gemini_api_key_aqui
OPENAI_API_KEY=your_openai_api_key_here
VERTEXAI_PROJECT=your_vertexai_project_here
VERTEXAI_LOCATION=us-central1
VERTEXAI_CREDENTIALS=path/to/credentials.json

# Keycloak
KEYCLOAK_URL=http://localhost:8080
KEYCLOAK_REALM=ia-markdown
KEYCLOAK_CLIENT_ID=ia-markdown-client
KEYCLOAK_CLIENT_SECRET=y6FAf0BHqoE7dXOBehqF8uk6UA8P7YN
KEYCLOAK_AUDIENCE=ia-markdown

# Redis
REDIS_URL=redis://localhost:6379/0

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8080

# Configurações
RATE_LIMIT_PER_MINUTE=1000
LOG_LEVEL=DEBUG
LOG_FORMAT=json
```

#### 1.2 Subir os containers
```bash
# Desenvolvimento
docker-compose -f docker/docker-compose.dev.yml up -d

# Verificar status
docker ps
```

### 2. Configuração do Banco de Dados

#### 2.1 Criar extensão PGVector
```bash
# Conectar no banco
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db

# Criar extensão
CREATE EXTENSION IF NOT EXISTS vector;

# Verificar extensões
\dx
```

#### 2.2 Executar migrações Alembic

**IMPORTANTE:** O Alembic precisa dos arquivos de configuração no container.

```bash
# Copiar arquivos de migração para o container
docker cp alembic.ini ia_api_dev:/app/alembic.ini
docker cp alembic/ ia_api_dev:/app/alembic/

# Executar migrações
docker exec -it ia_api_dev alembic upgrade head

# Verificar status
docker exec -it ia_api_dev alembic current
```

### 3. Migração de Embeddings

#### 3.1 Preparar scripts de migração
```bash
# Criar diretório scripts no container
docker exec -it ia_api_dev mkdir -p /app/scripts

# Copiar script de migração
docker cp scripts/migrate_to_pgvector.py ia_api_dev:/app/scripts/migrate_to_pgvector.py

# Verificar se foi copiado
docker exec -it ia_api_dev ls -la /app/scripts/
```

#### 3.2 Executar migração de embeddings
```bash
# Executar migração
docker exec -it ia_api_dev python /app/scripts/migrate_to_pgvector.py

# Verificar tabelas criadas
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db -c "\dt"
```

### 4. Verificação de Dados

#### 4.1 Verificar embeddings migrados
```bash
# Verificar tabelas de embeddings
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db -c "
SELECT 
    table_name, 
    (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = t.table_name) as columns,
    (SELECT COUNT(*) FROM langchain_pg_embedding WHERE collection_id = (
        SELECT uuid FROM langchain_pg_collection WHERE name = t.table_name
    )) as embeddings_count
FROM information_schema.tables t 
WHERE table_name LIKE '%langchain%';
"
```

#### 4.2 Verificar conteúdo dos embeddings
```bash
# Verificar embeddings de uma coleção específica
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db -c "
SELECT 
    c.name as collection_name,
    COUNT(e.id) as total_embeddings,
    AVG(array_length(e.embedding, 1)) as avg_embedding_dimension
FROM langchain_pg_collection c
LEFT JOIN langchain_pg_embedding e ON c.uuid = e.collection_id
GROUP BY c.name;
"
```

## 🔧 Desenvolvimento Local

### Configuração do Alembic Local

#### 1. Instalar dependências
```bash
pip install alembic psycopg2-binary
```

#### 2. Configurar alembic/env.py
```python
# Corrigir importações
from core.config import get_settings
from api.models import Base

# Adicionar função para converter URL async para sync
def get_database_url():
    url = settings.database_url
    if url.startswith("postgresql+asyncpg://"):
        url = url.replace("postgresql+asyncpg://", "postgresql://")
    return url
```

#### 3. Executar migrações localmente
```bash
# Verificar status
alembic current

# Executar migrações
alembic upgrade head

# Criar nova migração
alembic revision --autogenerate -m "descrição da migração"
```

### Migração de Embeddings Local

#### 1. Executar script de migração
```bash
python scripts/migrate_to_pgvector.py
```

#### 2. Verificar resultados
```bash
# Conectar no banco
psql -U api_user -d ia_vector_db -h localhost -p 5433

# Verificar tabelas
\dt

# Verificar embeddings
SELECT COUNT(*) FROM langchain_pg_embedding;
```

## 🐳 Docker - Fluxo Completo

### 1. Limpeza Inicial (se necessário)
```bash
# Parar e remover containers
docker-compose -f docker/docker-compose.dev.yml down

# Limpar volumes (CUIDADO: remove dados)
docker volume prune

# Subir novamente
docker-compose -f docker/docker-compose.dev.yml up -d
```

### 2. Configuração do Banco
```bash
# Aguardar banco estar pronto
docker exec -it postgres_db_ia_dev pg_isready -U api_user

# Criar extensão PGVector
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

### 3. Migrações Alembic
```bash
# Copiar arquivos de migração
docker cp alembic.ini ia_api_dev:/app/alembic.ini
docker cp alembic/ ia_api_dev:/app/alembic/

# Executar migrações
docker exec -it ia_api_dev alembic upgrade head
```

### 4. Migração de Embeddings
```bash
# Preparar scripts
docker exec -it ia_api_dev mkdir -p /app/scripts
docker cp scripts/migrate_to_pgvector.py ia_api_dev:/app/scripts/

# Executar migração
docker exec -it ia_api_dev python /app/scripts/migrate_to_pgvector.py
```

### 5. Verificação Final
```bash
# Verificar tabelas
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db -c "\dt"

# Verificar embeddings
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db -c "SELECT COUNT(*) FROM langchain_pg_embedding;"

# Testar API
curl -X GET "http://localhost:8000/" -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

## 📊 Monitoramento

### Logs dos Containers
```bash
# Logs da API
docker logs ia_api_dev

# Logs do banco
docker logs postgres_db_ia_dev

# Logs do Keycloak
docker logs keycloak_ia_dev
```

### Status dos Serviços
```bash
# Verificar saúde dos containers
docker ps

# Verificar uso de recursos
docker stats
```

## 🔍 Troubleshooting

### Problemas Comuns

#### 1. Erro de codificação UTF-8
```bash
# Verificar arquivo .env
file .env

# Recriar arquivo .env limpo
python create_clean_env.py
```

#### 2. Alembic não encontra configuração
```bash
# Verificar se arquivos foram copiados
docker exec -it ia_api_dev ls -la alembic.ini
docker exec -it ia_api_dev ls -la alembic/

# Copiar novamente se necessário
docker cp alembic.ini ia_api_dev:/app/alembic.ini
docker cp alembic/ ia_api_dev:/app/alembic/
```

#### 3. Extensão PGVector não encontrada
```bash
# Recriar extensão
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db -c "DROP EXTENSION IF EXISTS vector; CREATE EXTENSION vector;"
```

#### 4. Scripts de migração não encontrados
```bash
# Criar diretório e copiar scripts
docker exec -it ia_api_dev mkdir -p /app/scripts
docker cp scripts/migrate_to_pgvector.py ia_api_dev:/app/scripts/
```

## 📝 Próximos Passos

### Para Novas Migrações

1. **Desenvolvimento Local:**
   ```bash
   # Criar nova migração
   alembic revision --autogenerate -m "nova funcionalidade"
   
   # Aplicar migração
   alembic upgrade head
   ```

2. **Docker:**
   ```bash
   # Copiar nova migração para container
   docker cp alembic/versions/nova_migracao.py ia_api_dev:/app/alembic/versions/
   
   # Executar migração
   docker exec -it ia_api_dev alembic upgrade head
   ```

### Para Novos Embeddings

1. **Adicionar novos documentos em `docs/`**
2. **Executar script de migração:**
   ```bash
   # Local
   python scripts/migrate_to_pgvector.py
   
   # Docker
   docker exec -it ia_api_dev python /app/scripts/migrate_to_pgvector.py
   ```

## 🎯 Resumo do Processo

1. **Configuração:** `.env` + Docker Compose
2. **Banco:** Extensão PGVector + Migrações Alembic
3. **Embeddings:** Script de migração FAISS → PostgreSQL
4. **Verificação:** Tabelas + Dados + API funcionando

**Status Atual:** ✅ Banco configurado, ✅ Migrações aplicadas, ✅ Embeddings migrados