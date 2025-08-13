# 🚀 IA-MARKDOWN

<div align="center">

![IA-MARKDOWN](https://img.shields.io/badge/IA--MARKDOWN-v2.0-blue?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green?style=for-the-badge&logo=fastapi)
![React](https://img.shields.io/badge/React-18+-blue?style=for-the-badge&logo=react)
![TypeScript](https://img.shields.io/badge/TypeScript-5+-blue?style=for-the-badge&logo=typescript)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-blue?style=for-the-badge&logo=postgresql)
![Docker](https://img.shields.io/badge/Docker-24+-blue?style=for-the-badge&logo=docker)

**Sistema Avançado de Inteligência Artificial com Retrieval-Augmented Generation**

*Desenvolvido para o Ministério da Tecnologia e Inovação - MTI*

[![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18+-blue.svg)](https://reactjs.org)
[![TypeScript](https://img.shields.io/badge/TypeScript-5+-blue.svg)](https://typescriptlang.org)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](https://gitlab.mti.mt.gov.br/mti/IA-MARKDOWN/blob/main/LICENSE)

</div>

---

## 📋 Sumário

- [🎯 Visão Geral](#-visão-geral)
- [✨ Características](#-características)
- [🏗️ Arquitetura](#️-arquitetura)
- [🛠️ Stack Tecnológica](#️-stack-tecnológica)
- [📦 Pré-requisitos](#-pré-requisitos)
- [🚀 Quick Start](#-quick-start)
- [⚙️ Configuração](#️-configuração)
- [🐳 Docker](#-docker)
- [🔧 Desenvolvimento](#-desenvolvimento)
- [📊 Deploy](#-deploy)
- [🧪 Testes](#-testes)
- [📚 API Documentation](#-api-documentation)
- [🤝 Contribuição](#-contribuição)
- [📄 Licença](#-licença)

---

## 🎯 Visão Geral

O **IA-MARKDOWN** é uma plataforma de inteligência artificial que transforma documentos em conhecimento acessível através de conversas naturais. Utilizando técnicas avançadas de **Retrieval-Augmented Generation (RAG)**, o sistema fornece respostas precisas e contextualizadas baseadas na documentação do MTI.

### 🎯 Objetivo

Transformar a forma como os usuários interagem com documentos institucionais, oferecendo:
- **Busca inteligente** em documentos
- **Respostas contextualizadas** baseadas em fontes confiáveis
- **Interface conversacional** intuitiva
- **Integração com sistemas existentes** do MTI

---

## ✨ Características

### 🤖 Inteligência Artificial
- **Google Gemini Integration** - Modelo de linguagem avançado
- **RAG Pipeline** - Retrieval-Augmented Generation
- **Reflection Tools** - Auto-análise e melhoria de respostas
- **Web Search** - Busca complementar na internet

### 🔍 Busca e Processamento
- **Vector Search** - Busca semântica com pgvector
- **Document Processing** - Processamento inteligente de Markdown
- **Context Awareness** - Manutenção de contexto conversacional
- **Multi-source Retrieval** - Busca em múltiplas fontes

### 🌐 Interface e UX
- **React 18** - Interface moderna e responsiva
- **TypeScript** - Tipagem estática e desenvolvimento seguro
- **Tailwind CSS** - Design system consistente
- **Real-time Chat** - Conversação em tempo real

### 🔒 Segurança e Autenticação
- **Keycloak SSO** - Single Sign-On enterprise
- **JWT Tokens** - Autenticação stateless
- **Role-based Access** - Controle de acesso granular
- **HTTPS Enforcement** - Comunicação segura

### 🐳 Infraestrutura
- **Docker Containerization** - Deploy consistente
- **Microservices Architecture** - Escalabilidade
- **PostgreSQL + pgvector** - Banco vetorial
- **Proxy Reverso** - Configurado pela equipe de DevOps

---

## 🏗️ Arquitetura

```mermaid
graph TB
    subgraph "🌐 Frontend Layer"
        A[React App] --> B[TypeScript]
        B --> C[Tailwind CSS]
        C --> D[Keycloak Auth]
    end
    
    subgraph "⚙️ API Gateway"
        E[FastAPI] --> F[JWT Validation]
    end
    
    subgraph "🤖 AI Engine"
        H[LangChain Pipeline] --> I[Google Gemini]
        H --> J[Reflection Tools]
        H --> K[Web Search]
        K --> L[Serper API]
        K --> M[DuckDuckGo]
    end
    
    subgraph "💾 Data Layer"
        N[PostgreSQL] --> O[pgvector]
        N --> P[SQLAlchemy ORM]
        P --> Q[Alembic Migrations]
    end
    
    subgraph "🔍 Vector Search"
        R[Document Processor] --> S[Embeddings]
        S --> T[Vector Store]
        T --> U[Semantic Search]
    end
    
    A --> E
    E --> H
    H --> N
    R --> N
```

### 🔄 Fluxo de Dados

1. **Input Processing** - Usuário envia pergunta via React
2. **Authentication** - Keycloak valida credenciais
3. **Query Analysis** - Sistema analisa a intenção da pergunta
4. **Vector Search** - Busca documentos relevantes no pgvector
5. **Context Building** - Constrói contexto com documentos encontrados
6. **AI Generation** - Gemini gera resposta baseada no contexto
7. **Response Delivery** - Resposta é enviada de volta ao usuário

---

## 🛠️ Stack Tecnológica

### Backend
| Tecnologia | Versão | Propósito |
|------------|--------|-----------|
| **Python** | 3.12+ | Linguagem principal |
| **FastAPI** | 0.104+ | Framework web |
| **SQLAlchemy** | 2.0+ | ORM |
| **Alembic** | 1.12+ | Migrações |
| **LangChain** | 0.1+ | Framework IA |
| **Google Gemini** | Latest | LLM |
| **JWT** | - | Autenticação |
| **Poetry** | 1.7+ | Dependências |

### Frontend
| Tecnologia | Versão | Propósito |
|------------|--------|-----------|
| **React** | 18+ | UI Framework |
| **TypeScript** | 5+ | Tipagem |
| **Tailwind CSS** | 3.3+ | Styling |
| **Vite** | 5.0+ | Build Tool |
| **Keycloak** | 23+ | SSO |
| **npm** | 9+ | Package Manager |

### Infraestrutura
| Tecnologia | Versão | Propósito |
|------------|--------|-----------|
| **Docker** | 24+ | Containerização |
| **Docker Compose** | 2.20+ | Orquestração |
| **PostgreSQL** | 15+ | Database |
| **pgvector** | 0.5+ | Vector Extension |
| **Proxy Reverso** | - | Configurado por DevOps |
| **Git** | 2.30+ | Version Control |

---

## 📦 Pré-requisitos

### Sistema Operacional
- **Windows 10/11** (Recomendado)
- **Linux** (Ubuntu 20.04+)
- **macOS** (12.0+)

### Software Obrigatório

#### 🐍 Python Environment
```bash
# Verificar Python
python --version  # Deve ser 3.12+
pip --version     # Deve ser 23.0+
```

#### 🟢 Node.js Environment
```bash
# Verificar Node.js
node --version    # Deve ser 18+
npm --version     # Deve ser 9+
```

#### 🐳 Docker Environment
```bash
# Verificar Docker
docker --version           # Deve ser 24+
docker-compose --version   # Deve ser 2.20+
```

#### 📚 Poetry
```bash
# Verificar Poetry
poetry --version  # Deve ser 1.7+
```

### Hardware Recomendado
- **CPU**: 4 cores ou mais
- **RAM**: 8GB mínimo, 16GB recomendado
- **Storage**: 10GB espaço livre
- **Network**: Conexão estável com internet

---

## 🚀 Quick Start

### 1️⃣ Clone e Setup Inicial

```bash
# Clone o repositório
git clone https://gitlab.mti.mt.gov.br/mti/IA-MARKDOWN.git
cd IA-MARKDOWN

# Verificar estrutura
ls -la
```

### 2️⃣ Configuração do Ambiente

```bash
# Copiar arquivo de configuração
cp env.example .env

# Editar configurações (use seu editor preferido)
code .env  # VS Code
# ou
notepad .env  # Notepad
```

### 3️⃣ Instalação de Dependências

```bash
# Backend dependencies
.\dev.bat install

# Frontend dependencies
.\dev.bat install-frontend
```

### 4️⃣ Configuração do Banco de Dados

```sql
-- Conectar ao PostgreSQL
psql -U postgres

-- Criar database e usuário
CREATE DATABASE ia_vector_db;
CREATE USER api_user WITH PASSWORD 'api_ia_mti';
GRANT ALL PRIVILEGES ON DATABASE ia_vector_db TO api_user;

-- Conectar ao database criado
\c ia_vector_db

-- CRUCIAL: Criar extensão pgvector
CREATE EXTENSION IF NOT EXISTS vector;

-- Conceder privilégios
GRANT ALL ON SCHEMA public TO api_user;
```

### 5️⃣ Executar Migrações

```bash
# Aplicar migrações do banco
poetry run alembic upgrade head
```

### 6️⃣ Iniciar Serviços

```bash
# Iniciar todos os serviços
.\dev.bat docker-all-up

# Verificar status
docker ps
```

### 7️⃣ Acessar Aplicação

| Serviço | URL | Descrição |
|---------|-----|-----------|
| **Frontend** | http://localhost:3000 | Interface principal |
| **API Docs** | http://localhost:8000/docs | Swagger UI |
| **Keycloak** | http://localhost:8080 | Autenticação |

---

## ⚙️ Configuração

### 🔑 Variáveis de Ambiente Críticas

```env
# =============================================================================
# CONFIGURAÇÕES DE BANCO DE DADOS
# =============================================================================
DATABASE_URL=postgresql+asyncpg://api_user:api_ia_mti@localhost:5433/ia_vector_db

# =============================================================================
# CHAVES DE API (OBRIGATÓRIAS)
# =============================================================================
GEMINI_API_KEY=sua_chave_gemini_aqui
SERPER_API_KEY=sua_chave_serper_aqui

# =============================================================================
# CONFIGURAÇÕES KEYCLOAK
# =============================================================================
KEYCLOAK_URL=https://hml.login.mt.gov.br/auth
KEYCLOAK_REALM=mt-realm
KEYCLOAK_CLIENT_ID=sistema-mti-govtech-ia

# =============================================================================
# CONFIGURAÇÕES FRONTEND
# =============================================================================
VITE_API_URL=http://localhost:8000
VITE_KEYCLOAK_URL=https://hml.login.mt.gov.br/auth

# =============================================================================
# CONFIGURAÇÕES DE SEGURANÇA
# =============================================================================
SECRET_KEY=sua_chave_secreta_aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# =============================================================================
# CONFIGURAÇÕES DE IA
# =============================================================================
ENABLE_REFLECTION=true
ENABLE_WEB_SEARCH=true
TEMPERATURE=0.7
MAX_TOKENS=2048
```

### 🔐 Obtenção de Chaves de API

#### Google Gemini
1. Acesse [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Faça login com sua conta Google
3. Clique em "Create API Key"
4. Copie a chave gerada
5. Adicione ao arquivo `.env`:
   ```env
   GEMINI_API_KEY=AIzaSyC...  # Sua chave aqui
   ```

#### Serper API (Web Search)
1. Acesse [Serper.dev](https://serper.dev)
2. Crie uma conta gratuita
3. Acesse "API Keys" no dashboard
4. Copie sua chave
5. Adicione ao arquivo `.env`:
   ```env
   SERPER_API_KEY=abc123...  # Sua chave aqui
   ```

### 🔧 Configurações Avançadas

#### Performance Tuning
```env
# Configurações de performance
WORKERS=4
MAX_CONNECTIONS=100
TIMEOUT=30
```

#### Logging
```env
# Configurações de log
LOG_LEVEL=INFO
LOG_FORMAT=json
ENABLE_DEBUG=false
```

---

## 🐳 Docker

### 📦 Estrutura de Containers

```yaml
# docker/backend/docker-compose.yml
services:
  db:           # PostgreSQL + pgvector
  keycloak:     # SSO Authentication
  api:          # FastAPI Backend

# docker/frontend/docker-compose.yml
services:
  frontend:     # React + Vite
```

### 🚀 Comandos Docker Essenciais

```bash
# =============================================================================
# COMANDOS PRINCIPAIS
# =============================================================================

# Iniciar todos os serviços
.\dev.bat docker-all-up

# Parar todos os serviços
.\dev.bat docker-all-down

# =============================================================================
# MONITORAMENTO
# =============================================================================

# Ver status dos containers
docker ps

# Ver logs em tempo real
docker-compose -f docker/backend/docker-compose.yml logs -f

# Ver logs de um serviço específico
docker-compose -f docker/backend/docker-compose.yml logs -f api

# =============================================================================
# MANUTENÇÃO
# =============================================================================

# Reiniciar serviço específico
docker-compose -f docker/backend/docker-compose.yml restart api

# Rebuild imagens
.\dev.bat docker-build

# Limpar recursos não utilizados
docker system prune -a --volumes
```

### 🔧 Troubleshooting Docker

#### Container não inicia
```bash
# Verificar logs detalhados
docker-compose -f docker/backend/docker-compose.yml logs api

# Verificar recursos do sistema
docker system df

# Limpar cache
docker builder prune
```

#### Problemas de rede
```bash
# Verificar redes Docker
docker network ls

# Inspecionar rede específica
docker network inspect ia-markdown_default
```

---

## 🔧 Desenvolvimento

### 🛠️ Comandos de Desenvolvimento

```bash
# =============================================================================
# DESENVOLVIMENTO BACKEND
# =============================================================================

# Executar API em modo desenvolvimento
.\dev.bat dev

# Executar com hot reload
.\dev.bat dev-reload

# =============================================================================
# DESENVOLVIMENTO FRONTEND
# =============================================================================

# Executar frontend em modo desenvolvimento
.\dev.bat dev-frontend

# Build para produção
.\dev.bat build-frontend

# =============================================================================
# QUALIDADE DE CÓDIGO
# =============================================================================

# Verificar qualidade do código
.\dev.bat lint

# Formatar código
.\dev.bat format

# Executar testes
.\dev.bat test

# Cobertura de testes
.\dev.bat test-cov
```

### 📁 Estrutura do Projeto

```
IA-MARKDOWN/
├── 📁 src/                          # Backend source code
│   ├── 📁 api/                      # API layer
│   │   ├── 📁 routers/              # API endpoints
│   │   ├── 📁 schemas/              # Pydantic models
│   │   └── 📁 utils/                # API utilities
│   ├── 📁 ai/                       # AI system
│   │   ├── 📁 memory/               # Memory management
│   │   ├── 📁 pipeline/             # RAG pipeline
│   │   ├── 📁 prompt/               # Prompt templates
│   │   ├── 📁 retriever/            # Document retrieval
│   │   └── 📁 tools/                # AI tools
│   ├── 📁 core/                     # Core configurations
│   └── 📁 data/                     # Data layer
│       └── 📁 vectorstore/          # Vector database
├── 📁 frontend/                     # Frontend source code
│   ├── 📁 src/                      # React source
│   │   ├── 📁 components/           # React components
│   │   ├── 📁 hooks/                # Custom hooks
│   │   ├── 📁 lib/                  # Utilities
│   │   └── 📁 types/                # TypeScript types
│   └── 📁 public/                   # Static assets
├── 📁 docker/                       # Docker configurations
│   ├── 📁 backend/                  # Backend containers
│   └── 📁 frontend/                 # Frontend containers
├── 📁 docs/                         # Documentation
├── 📁 scripts/                      # Utility scripts
└── 📁 tests/                        # Test files
```

### 🔍 Debugging

#### Backend Debugging
```bash
# Executar com debug ativado
DEBUG=true .\dev.bat dev

# Ver logs detalhados
poetry run uvicorn src.api.main:app --reload --log-level debug
```

#### Frontend Debugging
```bash
# Executar com debug
npm run dev -- --debug

# Verificar build
npm run build -- --debug
```

---

## 📊 Deploy

### 🚀 Deploy em Produção

#### 1️⃣ Preparação do Ambiente

```bash
# Configurar ambiente de produção
cp env.example .env.prod

# Editar configurações de produção
nano .env.prod

# Build das imagens
.\dev.bat docker-build
```

#### 2️⃣ Configuração do Servidor

```bash
# Instalar Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Instalar Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Verificar instalação
docker --version
docker-compose --version
```

#### 3️⃣ PostgreSQL em Produção

```sql
-- Instalar PostgreSQL 15+
sudo apt update
sudo apt install postgresql postgresql-contrib

-- Instalar pgvector
sudo apt install postgresql-15-pgvector

-- Configurar banco
sudo -u postgres psql

CREATE DATABASE ia_vector_db;
CREATE USER api_user WITH PASSWORD 'senha_segura_aqui';
GRANT ALL PRIVILEGES ON DATABASE ia_vector_db TO api_user;
\c ia_vector_db
CREATE EXTENSION IF NOT EXISTS vector;
GRANT ALL ON SCHEMA public TO api_user;
```

#### 4️⃣ Configuração de Proxy Reverso

**Nota**: A configuração de proxy reverso será gerenciada pela equipe de DevOps.

Para desenvolvimento local, os serviços são acessados diretamente:
- **Frontend**: http://localhost:3000
- **API**: http://localhost:8000
- **Keycloak**: http://localhost:8080

#### 5️⃣ Docker Compose para Produção

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  db:
    image: pgvector/pgvector:pg16
    environment:
      POSTGRES_DB: ia_vector_db
      POSTGRES_USER: api_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5433:5432"
    restart: unless-stopped

  api:
    build: .
    environment:
      - DATABASE_URL=postgresql+asyncpg://api_user:${DB_PASSWORD}@db:5432/ia_vector_db
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - SERPER_API_KEY=${SERPER_API_KEY}
      - SECRET_KEY=${SECRET_KEY}
    depends_on:
      - db
    ports:
      - "8000:8000"
    restart: unless-stopped

  frontend:
    build: ./frontend
    ports:
      - "3000:80"
    depends_on:
      - api
    restart: unless-stopped

volumes:
  postgres_data:
```

#### 6️⃣ Executar Deploy

```bash
# Deploy em produção
docker-compose -f docker-compose.prod.yml up -d

# Verificar status
docker-compose -f docker-compose.prod.yml ps

# Monitorar logs
docker-compose -f docker-compose.prod.yml logs -f
```

### ☁️ Deploy em Cloud

#### AWS ECS

```bash
# Criar cluster
aws ecs create-cluster --cluster-name ia-markdown-cluster

# Criar task definition
aws ecs register-task-definition --cli-input-json file://task-definition.json

# Criar serviço
aws ecs create-service \
  --cluster ia-markdown-cluster \
  --service-name ia-markdown-service \
  --task-definition ia-markdown:1 \
  --desired-count 2
```

#### Google Cloud Run

```bash
# Build e push
gcloud builds submit --tag gcr.io/seu-projeto/ia-markdown

# Deploy
gcloud run deploy ia-markdown \
  --image gcr.io/seu-projeto/ia-markdown \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

---

## 🧪 Testes

### 🧪 Execução de Testes

```bash
# =============================================================================
# TESTES BACKEND
# =============================================================================

# Testes unitários
.\dev.bat test

# Testes com cobertura
.\dev.bat test-cov

# Testes específicos
poetry run pytest tests/ -v

# =============================================================================
# TESTES FRONTEND
# =============================================================================

# Testes do frontend
.\dev.bat test-frontend

# Testes específicos
npm test -- --watch

# =============================================================================
# TESTES DE INTEGRAÇÃO
# =============================================================================

# Testes end-to-end
.\dev.bat test-e2e

# Testes de API
.\dev.bat test-api
```

### 🔍 Testes Manuais

#### 1. Verificar Frontend
- Acesse: http://localhost:3000
- Teste login com Keycloak
- Verifique interface responsiva

#### 2. Verificar API
- Acesse: http://localhost:8000/docs
- Teste endpoints principais
- Verifique autenticação

#### 3. Testar Chat
- Faça login no sistema
- Envie uma pergunta
- Verifique resposta da IA

#### 4. Verificar Banco
```bash
# Conectar ao PostgreSQL
psql -U api_user -d ia_vector_db -h localhost -p 5433

# Verificar extensão pgvector
\dx vector

# Verificar tabelas
\dt
```

---

## 📚 API Documentation

### 🔗 URLs dos Serviços

| Ambiente | Frontend | API | Keycloak | Database |
|----------|----------|-----|----------|----------|
| **Local** | http://localhost:3000 | http://localhost:8000 | http://localhost:8080 | localhost:5433 |
| **Homologação** | https://hml.mti.mt.gov.br | https://api-hml.mti.mt.gov.br | https://hml.login.mt.gov.br | - |
| **Produção** | https://mti.mt.gov.br | https://api.mti.mt.gov.br | https://login.mt.gov.br | - |

### 📖 Documentação da API

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### 🔑 Autenticação

```bash
# Exemplo de autenticação
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "user", "password": "pass"}'
```

### 📡 Endpoints Principais

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| `POST` | `/auth/login` | Autenticação |
| `POST` | `/chat/send` | Enviar mensagem |
| `GET` | `/chat/history` | Histórico de chat |
| `GET` | `/health` | Health check |

---

## 🤝 Contribuição

### 📋 Como Contribuir

1. **Fork** o projeto
2. Crie uma **branch** para sua feature:
   ```bash
   git checkout -b feature/nova-funcionalidade
   ```
3. **Commit** suas mudanças:
   ```bash
   git commit -m 'feat: adiciona nova funcionalidade'
   ```
4. **Push** para a branch:
   ```bash
   git push origin feature/nova-funcionalidade
   ```
5. Abra um **Pull Request**

### 📝 Padrões de Código

#### Python (Backend)
```python
# PEP 8 compliance
def process_document(content: str) -> Dict[str, Any]:
    """Processa documento e retorna metadados.
    
    Args:
        content: Conteúdo do documento
        
    Returns:
        Dicionário com metadados processados
    """
    # Implementation
    pass
```

#### TypeScript (Frontend)
```typescript
// ESLint + Prettier compliance
interface ChatMessage {
  id: string;
  content: string;
  timestamp: Date;
  sender: 'user' | 'ai';
}

const sendMessage = async (message: string): Promise<ChatMessage> => {
  // Implementation
};
```

### 🔄 Conventional Commits

```bash
# Tipos de commit
feat: nova funcionalidade
fix: correção de bug
docs: documentação
style: formatação
refactor: refatoração
test: testes
chore: manutenção
```

### 🌿 Estrutura de Branches

- `main` - Código de produção
- `develop` - Código de desenvolvimento
- `feature/*` - Novas funcionalidades
- `bugfix/*` - Correções de bugs
- `hotfix/*` - Correções urgentes

---

## 📄 Licença

Este projeto está licenciado sob a **MIT License** - veja o arquivo [LICENSE](LICENSE) para detalhes.

### 📋 Termos de Uso

- **Uso Interno**: Apenas para o MTI
- **Distribuição**: Não permitida sem autorização
- **Modificações**: Permitidas para uso interno
- **Atribuição**: Mantenha os créditos originais

---

<div align="center">

**IA-MARKDOWN** - Transformando documentos em conhecimento inteligente

*Desenvolvido com ❤️ para o Ministério da Tecnologia e Inovação*

[![GitLab](https://img.shields.io/badge/GitLab-Repository-orange.svg)](https://gitlab.mti.mt.gov.br/mti/IA-MARKDOWN)
[![Issues](https://img.shields.io/badge/Issues-Report-red.svg)](https://gitlab.mti.mt.gov.br/mti/IA-MARKDOWN/-/issues)
[![Discussions](https://img.shields.io/badge/Discussions-Community-blue.svg)](https://gitlab.mti.mt.gov.br/mti/IA-MARKDOWN/-/issues)

</div>
