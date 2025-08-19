# IA-MARKDOWN Backend

docker exec -it ia_api_backend ls -la /app/alembic/versions/

Configurações do Sistema para futuras manutenções.

## 🚀 Tecnologias

- **Python 3.12** - Linguagem principal
- **FastAPI** - Framework web
- **PostgreSQL + pgvector** - Banco de dados com suporte a vetores
- **Alembic** - Migrações de banco de dados
- **JWT** - Autenticação e autorização
- **Docker** - Containerização
- **Poetry** - Gerenciamento de dependências

## 📋 Pré-requisitos

- Docker e Docker Compose
- Git
- Python 3.12+ (para desenvolvimento local)

## 🏗️ Estrutura do Projeto

```
backend/
├── src/
│   ├── api/           # Endpoints da API
│   ├── ai/            # Lógica de IA e pipelines
│   ├── core/          # Configurações centrais
│   └── data/          # Camada de dados
├── alembic/           # Migrações do banco
├── api_config/        # Configurações da API (separado de config/)
├── docker-compose.yml # Orquestração dos containers
└── Dockerfile         # Imagem Docker
```

## 🗄️ Migrações com Alembic

### Configuração Inicial

O projeto usa Alembic para gerenciar migrações do banco de dados PostgreSQL. As migrações estão localizadas em `alembic/versions/`.

### ⚡ Migrações e Vetores Automáticos

As migrações e criação de vetores são executadas automaticamente pelo script `scripts/start.sh` quando o container da API inicia. O script:
- Aguarda o banco estar disponível
- Executa `alembic upgrade heads` automaticamente
- Cria vetores dos documentos Markdown da pasta `docs/`
- Inicia a aplicação após as migrações e criação de vetores

### Estrutura das Migrações

```
alembic/
├── versions/
│   └── 001_initial_schema.py    # Schema inicial limpo
├── env.py             # Configuração do Alembic
└── script.py.mako     # Template para novas migrações
```

### Comandos Principais

#### 1. Verificar Status das Migrações
```bash
docker compose run --rm api alembic current
```

#### 2. Verificar Histórico
```bash
docker compose run --rm api alembic history
```

#### 3. Verificar Heads (Branches)
```bash
docker compose run --rm api alembic heads
```

#### 4. Aplicar Todas as Migrações
```bash
docker compose run --rm api alembic upgrade heads
```

#### 5. Aplicar Migração Específica
```bash
docker compose run --rm api alembic upgrade <revision_id>
```

#### 6. Reverter Migração
```bash
docker compose run --rm api alembic downgrade -1
```

### Resolução de Conflitos de Migrações

Se houver múltiplas heads (branches), use:
```bash
docker compose run --rm api alembic upgrade heads
```

### Criando Novas Migrações

1. **Gerar migração automática:**
```bash
docker compose run --rm api alembic revision --autogenerate -m "descrição da migração"
```

2. **Gerar migração manual:**
```bash
docker compose run --rm api alembic revision -m "descrição da migração"
```

### 📚 Criação de Vetores

O sistema processa automaticamente os documentos Markdown da pasta `docs/` e cria vetores no PostgreSQL:

#### Documentos Processados
- `regimento_interno_structured.md`
- `riscos_structured.md`
- `padroes.md`
- `pta_descricao_structured.md`
- `indicadores_structured.md`
- `oms_unidade.md`
- `iesgo_structured.md`
- `imgg_structured.md`
- `estatuto_social_structured.md`
- `estrutura_processos_structured.md`
- `diagnostico_imgg_structured.md`
- `diagnostico_iesgo_structured.md`
- `colaborador_unidade_structured.md`
- `Iniciativas.md`

#### Processamento Automático
- **Execução**: Automática no startup do container
- **Localização**: `docs/` (montada como volume)
- **Processadores**: Específicos para cada tipo de documento
- **Fallback**: Processamento genérico para documentos não mapeados

#### Recriar Vetores Manualmente
```bash
# Via API (se a aplicação estiver rodando)
curl -X POST http://localhost:8000/system/reindex

# Via container
docker compose run --rm api python -c "
from src.data.vectorstore.ingestion import process_and_ingest_documents
process_and_ingest_documents()
"
```

## 🐳 Docker Setup

### 1. Criar Rede Docker
```bash
docker network create docker_ia-network-dev
```

### 2. Subir Serviços
```bash
# Subir todos os serviços (migrações executadas automaticamente)
docker compose up -d
```

### 3. Verificar Status
```bash
docker compose ps
docker compose logs -f api
```

## 🔧 Configurações

### Variáveis de Ambiente

O projeto usa as seguintes variáveis principais:

```env
# Banco de Dados
DATABASE_URL=postgresql+asyncpg://api_user:api_ia_mti@db:5432/ia_vector_db

# Frontend (para referência)
VITE_API_URL=http://localhost:8000

# IA
GEMINI_API_KEY=your_gemini_api_key
LANGSMITH_API_KEY=your_langsmith_api_key

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000
```

### Arquivos de Configuração

- `api_config/pipeline_configs.json` - Configurações dos pipelines de IA
- `api_config/retriever_configs.json` - Configurações dos retrievers

## 📊 Banco de Dados

### Tabelas Principais

1. **pipeline_configs** - Configurações dos pipelines de IA
2. **prompt_configs** - Configurações de prompts
3. **vectorstore** - Documentos vetorizados

### Extensões PostgreSQL

- `pgvector` - Para operações com vetores

**NOTA**: A extensão `vector` é criada automaticamente pelo script `init-db.sql` quando o container PostgreSQL é inicializado.

## 🔍 Troubleshooting

### Erro: "Multiple head revisions"
```bash
# Verificar heads
docker compose run --rm api alembic heads

# Aplicar todas as migrações
docker compose run --rm api alembic upgrade heads
```

### Erro: "relation does not exist"
```bash
# Verificar se as migrações foram aplicadas
docker compose run --rm api alembic current

# Aplicar migrações se necessário
docker compose run --rm api alembic upgrade heads
```

### Erro: "Read-only file system"
- Verificar se a pasta `api_config` está montada com permissões de escrita
- Confirmar que não há conflitos com a pasta `config/` (reservada para DevOps)

### Erro: "attempted relative import beyond top-level package"
- Verificar importações relativas nos arquivos Python
- Usar importações absolutas quando necessário: `from src.api.models import ...`

## 🚀 Desenvolvimento

### Workflow de Desenvolvimento

1. Fazer checkout da branch correta
2. Subir containers com Docker (migrações e vetores automáticos)
3. Desenvolver e testar
4. Criar novas migrações se houver mudanças no banco
5. Adicionar novos documentos Markdown na pasta `docs/` para processamento automático

### Logs e Debug

```bash
# Logs da API
docker compose logs -f api

# Logs do banco
docker compose logs -f db


```

## 📝 Notas Importantes

1. **Pasta `config/`** - Reservada para a equipe de DevOps
2. **Pasta `api_config/`** - Para configurações da aplicação
3. **Migrações** - Sempre executar após mudanças no modelo de dados
4. **Rede Docker** - Criar `docker_ia-network-dev` antes de subir os serviços
