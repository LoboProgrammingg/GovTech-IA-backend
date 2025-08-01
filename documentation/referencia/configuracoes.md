# Configurações de Referência - IA-MARKDOWN

## ⚙️ Visão Geral das Configurações

Este documento fornece uma referência completa de todas as configurações disponíveis no IA-MARKDOWN.

## 🔧 Configurações de Ambiente

### Variáveis de Ambiente Principais

#### Autenticação e Segurança
```bash
# Chaves de Segurança
ACCESS_TOKEN_SECRET_KEY=sua_chave_secreta_muito_segura_aqui
REFRESH_TOKEN_SECRET_KEY=sua_chave_refresh_muito_segura_aqui
SECRET_KEY=sua_secret_key_muito_segura_aqui
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_MINUTES=1440
```

#### Banco de Dados
```bash
# PostgreSQL
DATABASE_URL=postgresql+asyncpg://api_user:api_ia_mti@localhost:5433/ia_vector_db
```

#### Inteligência Artificial
```bash
# Google Gemini
GEMINI_API_KEY=sua_chave_api_gemini_aqui

# LangSmith (Opcional)
LANGSMITH_API_KEY=sua_chave_langsmith_aqui
LANGSMITH_PROJECT=ia-markdown
```

#### Keycloak
```bash
# Autenticação
KEYCLOAK_URL=http://localhost:8080
KEYCLOAK_REALM=ia-markdown
KEYCLOAK_CLIENT_ID=ia-markdown-client
KEYCLOAK_CLIENT_SECRET=seu_client_secret_aqui
KEYCLOAK_AUDIENCE=ia-markdown-api
```

#### Redis
```bash
# Cache e Rate Limiting
REDIS_URL=redis://:redis_password@localhost:6379
```

#### API
```bash
# Configurações Gerais
ENVIRONMENT=development
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
LOG_LEVEL=INFO

# Rate Limiting
RATE_LIMIT_PER_MINUTE=100
RATE_LIMIT_PER_HOUR=1000
```

#### Ferramentas Opcionais
```bash
# Serper API (Busca Web)
SERPER_API_KEY=sua_chave_serper_aqui
```

## 📄 Configurações de Arquivos

### pyproject.toml

#### Configuração do Projeto
```toml
[tool.poetry]
name = "ia-markdown"
version = "3.0.0"
description = "API do Chatbot com RAG - Sistema de IA que utiliza múltiplos Vectorstores"
authors = ["matheuscamara@mti.mt.gov.br"]
readme = "README.md"
packages = [{include = "src"}]
```

#### Dependências Principais
```toml
[tool.poetry.dependencies]
python = "^3.10"
fastapi = "^0.104.0"
uvicorn = {extras = ["standard"], version = "^0.24.0"}
google-genai = "^0.3.0"
langchain = "^0.0.350"
langchain-community = "^0.0.10"
langchain-core = "^0.1.0"
langchain-google-genai = "^0.0.5"
pydantic = {extras = ["email"], version = "^2.5.0"}
pydantic-settings = "^2.1.0"
sqlalchemy = "^2.0.0"
alembic = "^1.12.0"
psycopg2-binary = "^2.9.0"
pgvector = "^0.4.1"
asyncpg = "^0.30.0"
redis = "^5.0.0"
python-keycloak = "^3.7.0"
```

#### Dependências de Desenvolvimento
```toml
[tool.poetry.group.dev.dependencies]
pytest = "^7.4.0"
pytest-asyncio = "^0.21.0"
black = "^23.0.0"
isort = "^5.12.0"
flake8 = "^6.0.0"
mypy = "^1.7.0"
pre-commit = "^3.5.0"
mkdocs = "^1.6.1"
mkdocs-material = "^9.6.16"
```

### Configurações de Ferramentas

#### Black (Formatador)
```toml
[tool.black]
line-length = 88
target-version = ['py310']
include = '\.pyi?$'
extend-exclude = '''
/(
  # directories
  \.eggs
  | \.git
  | \.hg
  | \.mypy_cache
  | \.tox
  | \.venv
  | build
  | dist
)/
'''
```

#### isort (Organizador de Imports)
```toml
[tool.isort]
profile = "black"
multi_line_output = 3
line_length = 88
known_first_party = ["src"]
```

#### MyPy (Type Checker)
```toml
[tool.mypy]
python_version = "3.10"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
disallow_incomplete_defs = true
check_untyped_defs = true
disallow_untyped_decorators = true
no_implicit_optional = true
warn_redundant_casts = true
warn_unused_ignores = true
```

### mkdocs.yml

#### Configuração Básica
```yaml
site_name: IA-MARKDOWN Documentation
site_description: Documentação completa do sistema de IA com RAG
site_author: Matheus Camara
site_url: https://github.com/matheuscamara/ia-markdown

repo_name: matheuscamara/ia-markdown
repo_url: https://github.com/matheuscamara/ia-markdown
edit_uri: edit/main/documentation/
```

#### Tema Material
```yaml
theme:
  name: material
  language: pt
  features:
    - navigation.tabs
    - navigation.sections
    - navigation.expand
    - navigation.top
    - search.suggest
    - search.highlight
    - content.code.copy
    - content.code.annotate
  palette:
    - scheme: default
      primary: indigo
      accent: indigo
      toggle:
        icon: material/brightness-auto
        name: Alternar esquema de cores
    - scheme: slate
      primary: indigo
      accent: indigo
      toggle:
        icon: material/brightness-7
        name: Alternar esquema de cores
```

#### Extensões Markdown
```yaml
markdown_extensions:
  - admonition
  - codehilite
  - footnotes
  - meta
  - pymdownx.emoji:
      emoji_generator: !!python/name:material.extensions.emoji.to_svg
  - pymdownx.highlight:
      anchor_linenums: true
      line_spans: __span
      pygments_lang_class: true
  - pymdownx.superfences:
      custom_fences:
        - name: mermaid
          class: mermaid
          format: !!python/name:pymdownx.superfences.fence_code_format
  - pymdownx.tasklist:
      custom_checkbox: true
```

### alembic.ini

#### Configuração de Migrações
```ini
[alembic]
script_location = alembic
sqlalchemy.url = postgresql+asyncpg://api_user:api_ia_mti@localhost:5433/ia_vector_db

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console
qualname =

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
datefmt = %H:%M:%S
```

### .pre-commit-config.yaml

#### Hooks de Pre-commit
```yaml
repos:
  - repo: https://github.com/psf/black
    rev: 23.0.0
    hooks:
      - id: black
        language_version: python3.10

  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort
        args: ["--profile", "black"]

  - repo: https://github.com/pycqa/flake8
    rev: 6.0.0
    hooks:
      - id: flake8
        args: ["--max-line-length=88"]
```

## 🐳 Configurações Docker

### docker-compose.dev.yml

#### Serviços de Desenvolvimento
```yaml
version: '3.8'

services:
  db:
    image: pgvector/pgvector:pg16
    container_name: postgres_db_ia_dev
    restart: unless-stopped
    ports:
      - "5433:5432"
    environment:
      POSTGRES_USER: api_user
      POSTGRES_PASSWORD: api_ia_mti
      POSTGRES_DB: ia_vector_db
      POSTGRES_INITDB_ARGS: "--encoding=UTF-8 --lc-collate=C --lc-ctype=C"
    volumes:
      - postgres_data_dev:/var/lib/postgresql/data
      - ./init-keycloak.sql:/docker-entrypoint-initdb.d/01-init-keycloak.sql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U api_user -d ia_vector_db"]
      interval: 30s
      timeout: 10s
      retries: 5
      start_period: 60s
    networks:
      - ia-network-dev

  pgadmin:
    image: dpage/pgadmin4:latest
    container_name: pgadmin_ia_dev
    restart: unless-stopped
    ports:
      - "5050:80"
    environment:
      PGADMIN_DEFAULT_EMAIL: admin@example.com
      PGADMIN_DEFAULT_PASSWORD: admin
      PGADMIN_CONFIG_SERVER_MODE: 'False'
      PGADMIN_CONFIG_MASTER_PASSWORD_REQUIRED: 'False'
    volumes:
      - pgadmin_data_dev:/var/lib/pgadmin
    depends_on:
      db:
        condition: service_healthy
    networks:
      - ia-network-dev

  keycloak:
    image: quay.io/keycloak/keycloak:24.0.2
    container_name: keycloak_ia_dev
    restart: unless-stopped
    ports:
      - "8080:8080"
    environment:
      KEYCLOAK_ADMIN: admin
      KEYCLOAK_ADMIN_PASSWORD: admin
      KC_DB: postgres
      KC_DB_URL: jdbc:postgresql://db:5432/keycloak_db
      KC_DB_USERNAME: keycloak_user
      KC_DB_PASSWORD: keycloak_pass
      KC_HEALTH_ENABLED: "true"
      KC_METRICS_ENABLED: "true"
    command: start-dev
    depends_on:
      db:
        condition: service_healthy
    healthcheck:
      test: ["CMD-SHELL", "timeout 10 bash -c 'cat < /dev/null > /dev/tcp/127.0.0.1/8080' || exit 1"]
      interval: 30s
      timeout: 10s
      retries: 10
      start_period: 120s
    networks:
      - ia-network-dev

  redis:
    image: redis:7-alpine
    container_name: redis_ia_dev
    restart: unless-stopped
    ports:
      - "6379:6379"
    command: redis-server --appendonly yes --requirepass redis_password
    volumes:
      - redis_data_dev:/data
    healthcheck:
      test: ["CMD", "redis-cli", "--raw", "incr", "ping"]
      interval: 30s
      timeout: 10s
      retries: 3
    networks:
      - ia-network-dev

volumes:
  postgres_data_dev:
  pgadmin_data_dev:
  redis_data_dev:

networks:
  ia-network-dev:
    driver: bridge
```

### Dockerfile

#### Imagem Principal
```dockerfile
# Use the official Python image as a base
FROM python:3.10-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV POETRY_VERSION=1.7.1
ENV POETRY_HOME="/opt/poetry"
ENV POETRY_VENV_IN_PROJECT=1
ENV POETRY_CACHE_DIR=/opt/poetry/cache

# Add Poetry to PATH
ENV PATH="$POETRY_HOME/bin:$PATH"

# Install system dependencies
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential \
        curl \
        git \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -

# Set working directory
WORKDIR /app

# Copy Poetry files
COPY pyproject.toml poetry.lock ./

# Install dependencies
RUN poetry install --no-dev --no-interaction --no-ansi

# Copy application code
COPY . .

# Create non-root user
RUN adduser --disabled-password --gecos '' appuser
RUN chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run the application
CMD ["poetry", "run", "uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🔧 Configurações de IA

### pipeline_configs.json

#### Configurações de Pipeline
```json
{
  "default_pipeline": {
    "name": "default",
    "description": "Pipeline padrão para processamento",
    "retriever": "default_retriever",
    "llm": "gemini",
    "memory": true,
    "config": {
      "max_tokens": 1000,
      "temperature": 0.7,
      "top_p": 0.9,
      "top_k": 40
    }
  },
  "specialized_pipeline": {
    "name": "specialized",
    "description": "Pipeline especializado para documentos técnicos",
    "retriever": "technical_retriever",
    "llm": "gemini",
    "memory": false,
    "config": {
      "max_tokens": 1500,
      "temperature": 0.3,
      "top_p": 0.8,
      "top_k": 20
    }
  }
}
```

### retriever_configs.json

#### Configurações de Retrievers
```json
{
  "default_retriever": {
    "name": "default",
    "type": "pgvector",
    "collection": "default",
    "config": {
      "k": 5,
      "similarity_threshold": 0.7,
      "search_type": "similarity"
    }
  },
  "technical_retriever": {
    "name": "technical",
    "type": "pgvector",
    "collection": "technical_docs",
    "config": {
      "k": 8,
      "similarity_threshold": 0.8,
      "search_type": "similarity"
    }
  },
  "web_search_retriever": {
    "name": "web_search",
    "type": "web",
    "config": {
      "max_results": 5,
      "timeout": 30,
      "allowed_sites": [
        "https://www.gov.br",
        "https://www.mti.gov.br"
      ]
    }
  }
}
```

## 📊 Configurações de Monitoramento

### Logging Configuration
```python
LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "json": {
            "format": "%(asctime)s %(name)s %(levelname)s %(message)s"
        },
        "detailed": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s"
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "json",
            "level": "INFO"
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": "logs/app.log",
            "maxBytes": 10485760,  # 10MB
            "backupCount": 5,
            "formatter": "detailed",
            "level": "DEBUG"
        },
        "error_file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": "logs/error.log",
            "maxBytes": 10485760,  # 10MB
            "backupCount": 5,
            "formatter": "detailed",
            "level": "ERROR"
        }
    },
    "loggers": {
        "src": {
            "handlers": ["console", "file", "error_file"],
            "level": "INFO",
            "propagate": False
        },
        "uvicorn": {
            "handlers": ["console", "file"],
            "level": "INFO",
            "propagate": False
        }
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO"
    }
}
```

### Rate Limiting Configuration
```python
RATE_LIMIT_CONFIG = {
    "default": {
        "requests_per_minute": 100,
        "requests_per_hour": 1000,
        "requests_per_day": 10000
    },
    "chat": {
        "requests_per_minute": 50,
        "requests_per_hour": 500,
        "requests_per_day": 5000
    },
    "admin": {
        "requests_per_minute": 200,
        "requests_per_hour": 2000,
        "requests_per_day": 20000
    }
}
```

## 🔒 Configurações de Segurança

### CORS Configuration
```python
CORS_CONFIG = {
    "allow_origins": [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:3000"
    ],
    "allow_credentials": True,
    "allow_methods": ["*"],
    "allow_headers": ["*"],
    "expose_headers": ["*"]
}
```

### Security Headers
```python
SECURITY_HEADERS = {
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "X-XSS-Protection": "1; mode=block",
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    "Content-Security-Policy": "default-src 'self'"
}
```

## 🧪 Configurações de Testes

### pytest.ini
```ini
[tool:pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = 
    -v
    --tb=short
    --strict-markers
    --disable-warnings
markers =
    slow: marks tests as slow (deselect with '-m "not slow"')
    integration: marks tests as integration tests
    unit: marks tests as unit tests
    api: marks tests as API tests
```

### Test Configuration
```python
TEST_CONFIG = {
    "database_url": "sqlite:///./test.db",
    "redis_url": "redis://localhost:6379/1",
    "test_timeout": 30,
    "parallel_workers": 4,
    "coverage_threshold": 80
}
```

## 📈 Configurações de Performance

### Database Connection Pool
```python
DB_POOL_CONFIG = {
    "min_size": 5,
    "max_size": 20,
    "max_queries": 50000,
    "max_overflow": 10,
    "pool_timeout": 30,
    "pool_recycle": 3600
}
```

### Cache Configuration
```python
CACHE_CONFIG = {
    "default_ttl": 3600,  # 1 hour
    "max_size": 1000,
    "eviction_policy": "lru",
    "compression": True,
    "serializer": "json"
}
```

---

Esta documentação fornece uma referência completa de todas as configurações disponíveis no IA-MARKDOWN, permitindo personalização e otimização do sistema conforme necessário. 