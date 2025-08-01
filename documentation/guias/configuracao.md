# Guia de Configuração - IA-MARKDOWN

## ⚙️ Configuração Completa do Sistema

Este guia detalha como configurar todos os componentes do IA-MARKDOWN para funcionamento adequado.

## 🔧 Configuração de Variáveis de Ambiente

### Arquivo .env Principal

Crie um arquivo `.env` na raiz do projeto com as seguintes variáveis:

```bash
# =============================================================================
# CHAVES DE SEGURANÇA
# =============================================================================
ACCESS_TOKEN_SECRET_KEY=sua_chave_secreta_muito_segura_aqui
REFRESH_TOKEN_SECRET_KEY=sua_chave_refresh_muito_segura_aqui
SECRET_KEY=sua_secret_key_muito_segura_aqui
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_MINUTES=1440

# =============================================================================
# BANCO DE DADOS
# =============================================================================
DATABASE_URL=postgresql+asyncpg://api_user:api_ia_mti@localhost:5433/ia_vector_db

# =============================================================================
# GOOGLE GEMINI
# =============================================================================
GEMINI_API_KEY=sua_chave_api_gemini_aqui

# =============================================================================
# KEYCLOAK - AUTENTICAÇÃO
# =============================================================================
KEYCLOAK_URL=http://localhost:8080
KEYCLOAK_REALM=master
KEYCLOAK_CLIENT_ID=ia-markdown-client
KEYCLOAK_CLIENT_SECRET=seu_client_secret_aqui
KEYCLOAK_AUDIENCE=ia-markdown-api

# =============================================================================
# REDIS - CACHE E RATE LIMITING
# =============================================================================
REDIS_URL=redis://:redis_password@localhost:6379

# =============================================================================
# CONFIGURAÇÕES GERAIS
# =============================================================================
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000,http://127.0.0.1:3000
ENVIRONMENT=development

# =============================================================================
# SERPER API - BUSCA WEB (OPCIONAL)
# =============================================================================
SERPER_API_KEY=sua_chave_serper_aqui
```

## 🗄️ Configuração do Banco de Dados

### 1. PostgreSQL com pgvector

O projeto usa PostgreSQL com a extensão pgvector para armazenamento de vetores.

```bash
# Verificar se o banco está rodando
docker ps | grep postgres

# Conectar ao banco
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db

# Verificar extensão pgvector
\dx vector
```

### 2. Aplicar Migrações

```bash
# Aplicar migrações existentes
poetry run alembic upgrade head

# Verificar status das migrações
poetry run alembic current
poetry run alembic history
```

### 3. Configuração do pgvector

```sql
-- Verificar se a extensão está instalada
SELECT * FROM pg_extension WHERE extname = 'vector';

-- Criar extensão se não existir
CREATE EXTENSION IF NOT EXISTS vector;

-- Verificar tabelas de vetores
SELECT table_name FROM information_schema.tables 
WHERE table_schema = 'public' AND table_name LIKE '%vector%';
```

## 🔐 Configuração do Keycloak

### 1. Acesso ao Keycloak

```bash
# URL do Keycloak
http://localhost:8080

# Credenciais de administrador
Username: admin
Password: admin
```

### 2. Configuração do Realm

1. **Acesse o Keycloak** em `http://localhost:8080`
2. **Faça login** com admin/admin
3. **Crie um novo realm** chamado `ia-markdown`
4. **Configure as políticas** de segurança

### 3. Configuração do Client

1. **Crie um novo client**:
   - Client ID: `ia-markdown-client`
   - Client Protocol: `openid-connect`
   - Access Type: `confidential`

2. **Configure as URLs**:
   - Valid Redirect URIs: `http://localhost:8000/*`
   - Web Origins: `http://localhost:8000`

3. **Obtenha o Client Secret**:
   - Vá em Credentials
   - Copie o Secret

### 4. Configuração de Usuários

1. **Crie usuários de teste**:
   - Username: `test_user`
   - Email: `test@example.com`
   - Password: `test123`

2. **Configure roles** conforme necessário

## 🧠 Configuração do Google Gemini

### 1. Obter API Key

1. **Acesse** [Google AI Studio](https://makersuite.google.com/app/apikey)
2. **Crie uma nova API key**
3. **Copie a chave** para o arquivo `.env`

### 2. Verificar Configuração

```bash
# Testar conexão com Gemini
poetry run python -c "
import os
from dotenv import load_dotenv
load_dotenv()
print('GEMINI_API_KEY:', '✅ Configurado' if os.getenv('GEMINI_API_KEY') else '❌ Não configurado')
"
```

## 🔄 Configuração do Redis

### 1. Verificar Redis

```bash
# Verificar se Redis está rodando
docker ps | grep redis

# Testar conexão
docker exec -it redis_ia_dev redis-cli -a redis_password ping
```

### 2. Configuração de Cache

O Redis é usado para:
- **Rate limiting** de requisições
- **Cache** de respostas
- **Sessões** temporárias

## 📊 Configuração do Vectorstore

### 1. Verificar Vectorstores Disponíveis

```bash
# Listar vectorstores configurados
poetry run python -c "
from src.data.vectorstore.vectorstore_handler import list_available_vectorstores
print('Vectorstores:', list_available_vectorstores())
"
```

### 2. Configuração de Collections

O sistema usa as seguintes collections:

| Collection | Descrição |
|------------|-----------|
| `collection_iniciativas` | Documentos de iniciativas |
| `collection_iesgo` | Documentos IESGO |
| `collection_imgg` | Documentos IMGG |
| `collection_indicadores` | Indicadores |
| `collection_padroes` | Padrões |
| `collection_riscos` | Riscos |
| `collection_estatuto_social` | Estatuto Social |
| `collection_estrutura_processos` | Estrutura e Processos |
| `collection_regimento_interno` | Regimento Interno |

### 3. Ingestão de Documentos

```bash
# Processar documentos para vectorstore
poetry run python src/data/vectorstore/ingestion.py
```

## 🔧 Configurações de Pipeline

### 1. Pipeline Configs

O arquivo `pipeline_configs.json` define as configurações dos pipelines de IA:

```json
{
  "default_pipeline": {
    "name": "default",
    "description": "Pipeline padrão para processamento",
    "retriever": "default_retriever",
    "llm": "gemini",
    "memory": true
  }
}
```

### 2. Retriever Configs

O arquivo `retriever_configs.json` define os retrievers:

```json
{
  "default_retriever": {
    "name": "default",
    "type": "pgvector",
    "collection": "default",
    "k": 5,
    "similarity_threshold": 0.7
  }
}
```

## 🧪 Configuração de Testes

### 1. Configuração do pytest

```bash
# Executar todos os testes
poetry run pytest

# Executar testes específicos
poetry run pytest tests/test_api.py

# Executar com coverage
poetry run pytest --cov=src
```

### 2. Configuração de Testes de IA

```bash
# Testes de web search
poetry run python test_web_search_specific.py

# Testes de LangSmith
poetry run python test_langsmith.py
```

## 📝 Configuração de Logs

### 1. Configuração de Logging

O sistema usa logging estruturado. Configure no arquivo de configuração:

```python
# src/core/config.py
LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "json": {
            "format": "%(asctime)s %(name)s %(levelname)s %(message)s"
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "json"
        }
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO"
    }
}
```

## 🔍 Verificação de Configuração

### 1. Script de Verificação

```bash
# Verificar todas as configurações
poetry run python -c "
import os
from dotenv import load_dotenv
load_dotenv()

checks = [
    ('DATABASE_URL', 'Banco de dados'),
    ('GEMINI_API_KEY', 'Google Gemini'),
    ('KEYCLOAK_URL', 'Keycloak'),
    ('REDIS_URL', 'Redis'),
    ('ACCESS_TOKEN_SECRET_KEY', 'Chaves de segurança')
]

print('🔍 Verificação de Configuração:')
for var, name in checks:
    value = os.getenv(var)
    status = '✅' if value else '❌'
    print(f'{status} {name}: {var}')

print('\n🎯 Próximos passos:')
print('1. Configure todas as variáveis marcadas com ❌')
print('2. Execute: poetry run alembic upgrade head')
print('3. Teste: .\\dev.bat test')
"
```

### 2. Teste de Integração

```bash
# Teste completo do sistema
.\dev.bat test

# Teste da API
.\dev.bat dev
# Em outro terminal:
curl http://localhost:8000/health
```

## 🚨 Troubleshooting

### Problema: Vectorstore não carrega
```bash
# Verificar conexão com banco
poetry run python -c "
from src.data.vectorstore.vectorstore_handler import get_connection_string
print('Conexão:', get_connection_string())
"

# Verificar extensão pgvector
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db -c "SELECT * FROM pg_extension WHERE extname = 'vector';"
```

### Problema: Keycloak não conecta
```bash
# Verificar se Keycloak está rodando
docker ps | grep keycloak

# Verificar logs
cd docker && docker-compose -f docker-compose.dev.yml logs keycloak
```

### Problema: Gemini não funciona
```bash
# Verificar API key
poetry run python -c "
import os
from dotenv import load_dotenv
load_dotenv()
key = os.getenv('GEMINI_API_KEY')
print('API Key:', '✅ Configurada' if key else '❌ Não configurada')
"
```

## ✅ Checklist de Configuração

- [ ] Arquivo `.env` configurado
- [ ] PostgreSQL rodando com pgvector
- [ ] Migrações aplicadas
- [ ] Keycloak configurado
- [ ] Google Gemini API key configurada
- [ ] Redis rodando
- [ ] Vectorstores configurados
- [ ] Testes passando
- [ ] API respondendo

---

**🎉 Configuração concluída!** O sistema está pronto para uso. 