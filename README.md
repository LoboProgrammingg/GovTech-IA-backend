# 🤖 IA-MARKDOWN - Sistema de Inteligência Artificial com RAG

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![LangChain](https://img.shields.io/badge/LangChain-0.0.350+-orange.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-13+-blue.svg)
![Docker](https://img.shields.io/badge/Docker-20.10+-blue.svg)
![License](https://img.shields.io/badge/License-MTI%20Internal-red.svg)

**Sistema Avançado de IA com RAG para Documentação Governamental da MTI**

[🚀 Início Rápido](#-inicialização-rápida) • [📚 Documentação](#-documentação-estruturada-da-mti) • [🌐 API](#-apis-e-endpoints) • [🧠 IA](#-funcionalidades-de-ia-avançadas) • [📊 Monitoramento](#-monitoramento-e-observabilidade)

</div>

---

## 📋 Visão Geral

O **IA-MARKDOWN** é um sistema avançado de Inteligência Artificial que utiliza técnicas de **RAG (Retrieval-Augmented Generation)** para fornecer respostas inteligentes baseadas em documentação estruturada. O sistema é desenvolvido para o **MTI (Empresa Mato-grossense de Tecnologia da Informação)** e utiliza múltiplos vectorstores para consultar diferentes tipos de documentação governamental.

### 🎯 Objetivo Principal
Fornecer um chatbot inteligente capaz de responder perguntas sobre documentação governamental da MTI, utilizando IA generativa com contexto específico e memória de conversas.

### 🏢 Contexto Organizacional
- **Empresa**: MTI (Empresa Mato-grossense de Tecnologia da Informação)
- **CNPJ**: 15.011.059/0001-52
- **Natureza**: Empresa pública dotada de personalidade jurídica de direito privado
- **Criação**: 1973 (inicialmente CEPROMAT)
- **Capital**: R$ 100.000.000,00
- **Vinculação**: Secretaria de Estado de Planejamento e Gestão (SEPLAG)

### 🎯 Missão e Visão
- **Missão**: Prover soluções de TIC para a transformação digital do governo e melhoria da vida do cidadão
- **Visão**: Ser reconhecida como provedora de TIC estratégica para a administração pública estadual
- **Valores**: Ética, Agilidade, Comprometimento, Trabalho em Equipe, Inovação

---

## 🏗️ Arquitetura do Sistema

### 🛠️ Stack Tecnológico Principal

| Categoria | Tecnologia | Versão | Descrição |
|-----------|------------|--------|-----------|
| **🐍 Backend** | FastAPI | 0.104+ | Framework web moderno e rápido |
| **🤖 IA/ML** | LangChain | 0.0.350+ | Framework para aplicações com LLMs |
| **🤖 IA/ML** | Google Gemini | 2.5 Pro | Modelo de linguagem principal |
| **🗄️ Banco** | PostgreSQL | 13+ | Banco de dados principal |
| **🗄️ Banco** | PGVector | 0.4+ | Extensão para vetores |
| **🔐 Auth** | Keycloak | 21+ | Sistema de autenticação |
| **🔐 Auth** | JWT | - | Tokens de autenticação |
| **🐳 Container** | Docker | 20.10+ | Containerização |
| **🐳 Container** | Docker Compose | 2.0+ | Orquestração |
| **🗃️ ORM** | SQLAlchemy | 2.0+ | ORM para banco de dados |
| **🗃️ ORM** | Alembic | 1.12+ | Migrações de banco |
| **📊 Monitor** | LangSmith | - | Monitoramento de IA |

### 📊 Diagrama de Arquitetura Geral

```mermaid
graph TB
    subgraph "Frontend"
        UI[Interface Web]
        Mobile[App Mobile]
    end
    
    subgraph "API Gateway"
        API[FastAPI Backend]
        Auth[Keycloak Auth]
    end
    
    subgraph "AI Layer"
        LangChain[LangChain Framework]
        Gemini[Google Gemini 2.5 Pro]
        RAG[RAG Pipeline]
        Memory[Conversation Memory]
    end
    
    subgraph "Data Layer"
        PG[(PostgreSQL)]
        Vectors[(PGVector)]
        Docs[Documentation]
    end
    
    subgraph "External Services"
        WebSearch[Web Search API]
        LangSmith[LangSmith Monitoring]
    end
    
    UI --> API
    Mobile --> API
    API --> Auth
    API --> LangChain
    LangChain --> Gemini
    LangChain --> RAG
    RAG --> Vectors
    RAG --> Docs
    LangChain --> Memory
    Memory --> PG
    RAG --> WebSearch
    LangChain --> LangSmith
```

### 🔄 Fluxo de Processamento de Consultas

```mermaid
sequenceDiagram
    participant U as Usuário
    participant API as FastAPI
    participant Auth as Keycloak
    participant AI as LangChain
    participant DB as PostgreSQL
    participant Vector as PGVector
    participant Gemini as Gemini 2.5 Pro
    
    U->>API: Enviar pergunta
    API->>Auth: Validar token
    Auth-->>API: Token válido
    API->>AI: Processar consulta
    AI->>Vector: Buscar documentos relevantes
    Vector-->>AI: Documentos encontrados
    AI->>DB: Recuperar memória da conversa
    DB-->>AI: Histórico da sessão
    AI->>Gemini: Gerar resposta com contexto
    Gemini-->>AI: Resposta gerada
    AI->>DB: Salvar na memória
    AI-->>API: Resposta formatada
    API-->>U: Resposta final
```

### 🏛️ Estrutura Modular Detalhada

```mermaid
graph TD
    subgraph "Backend Root"
        A[backend/]
    end
    
    subgraph "Source Code"
        B[src/]
        B1[ai/]
        B2[api/]
        B3[core/]
        B4[data/]
    end
    
    subgraph "AI Module"
        C1[memory/]
        C2[pipeline/]
        C3[prompt/]
        C4[retriever/]
        C5[tools/]
    end
    
    subgraph "API Module"
        D1[routers/]
        D2[schemas/]
        D3[utils/]
        D4[main.py]
    end
    
    subgraph "Data Module"
        E1[vectorstore/]
        E2[database.py]
        E3[models.py]
    end
    
    subgraph "Documentation"
        F[docs/]
        F1[*.md files]
    end
    
    subgraph "Configuration"
        G[api_config/]
        H[config/]
    end
    
    A --> B
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    
    B1 --> C1
    B1 --> C2
    B1 --> C3
    B1 --> C4
    B1 --> C5
    
    B2 --> D1
    B2 --> D2
    B2 --> D3
    B2 --> D4
    
    B4 --> E1
    B4 --> E2
    B4 --> E3
    
    A --> F
    A --> G
    A --> H
```

### 📁 Estrutura de Diretórios

```
backend/
├── 📁 src/                          # Código fonte principal
│   ├── 🧠 ai/                       # Módulo de Inteligência Artificial
│   │   ├── 📁 memory/              # Gerenciamento de memória de conversas
│   │   ├── 📁 pipeline/            # Pipeline de processamento de IA
│   │   ├── 📁 prompt/              # Templates de prompts XML otimizados
│   │   ├── 📁 retriever/           # Sistema de recuperação RAG
│   │   └── 📁 tools/               # Ferramentas de IA (Web Search, Reflection)
│   ├── 🌐 api/                      # API REST FastAPI
│   │   ├── 📁 routers/             # Endpoints da API organizados por domínio
│   │   ├── 📁 schemas/             # Modelos Pydantic para validação
│   │   ├── 📁 utils/               # Utilitários da API
│   │   └── 📄 main.py              # Aplicação principal FastAPI
│   ├── ⚙️ core/                     # Configurações e núcleo do sistema
│   │   ├── 📄 config.py            # Configurações centralizadas
│   │   ├── 📄 security.py          # Configurações de segurança
│   │   └── 📄 logging_config.py    # Configuração de logs
│   └── 💾 data/                     # Camada de dados e vectorstore
│       ├── 📁 vectorstore/         # Gerenciamento de vetores PGVector
│       ├── 📄 database.py          # Configuração do banco de dados
│       └── 📄 models.py            # Modelos SQLAlchemy
├── 📁 docs/                         # Documentação estruturada da MTI (14 arquivos)
├── 📁 api_config/                   # Configurações específicas de IA
├── 📁 config/                       # Configurações do sistema
│   └── 📁 kubernetes/              # Configurações K8s para produção
├── 📁 alembic/                      # Migrações do banco de dados
├── 📄 docker-compose.yml            # Orquestração de serviços
├── 📄 Dockerfile                    # Containerização da aplicação
├── 📄 pyproject.toml               # Dependências e configuração Poetry
└── 📄 README.md                     # Documentação principal
```

---

## 🚀 Tecnologias e Ferramentas

<div align="center">

### 🏆 **Stack Tecnológico Completo**

</div>

| Categoria | Tecnologia | Versão | Descrição |
|-----------|------------|--------|-----------|
| **🤖 Inteligência Artificial** | LangChain | 0.0.350+ | Framework para aplicações com LLMs |
| **🤖 Inteligência Artificial** | Google Gemini | 2.5 Pro | Modelo de linguagem principal |
| **🤖 Inteligência Artificial** | RAG | - | Retrieval-Augmented Generation |
| **🤖 Inteligência Artificial** | PGVector | 0.4+ | Armazenamento de vetores |
| **🌐 Backend** | FastAPI | 0.104+ | Framework web moderno |
| **🌐 Backend** | Uvicorn | 0.24+ | Servidor ASGI |
| **🌐 Backend** | Pydantic | 2.5+ | Validação de dados |
| **🗄️ Banco de Dados** | PostgreSQL | 13+ | Banco de dados principal |
| **🗄️ Banco de Dados** | SQLAlchemy | 2.0+ | ORM para banco de dados |
| **🗄️ Banco de Dados** | Alembic | 1.12+ | Migrações de banco |
| **🔐 Segurança** | Keycloak | 21+ | Sistema de autenticação |
| **🔐 Segurança** | JWT | - | Tokens de autenticação |
| **🔐 Segurança** | CORS | - | Configuração de origens |
| **🐳 Infraestrutura** | Docker | 20.10+ | Containerização |
| **🐳 Infraestrutura** | Docker Compose | 2.0+ | Orquestração |
| **🐳 Infraestrutura** | Poetry | 1.4+ | Gerenciamento de dependências |
| **📊 Monitoramento** | LangSmith | - | Monitoramento de IA |
| **📊 Monitoramento** | Serper API | - | Busca na web |

---

## 📚 Documentação Estruturada da MTI

O sistema trabalha com **14 documentos** estruturados da MTI, organizados em duas categorias principais:

### 📋 Categorização dos Documentos

```mermaid
graph LR
    subgraph "Documentos para Unidades Específicas"
        A1[colaborador_unidade_structured.md]
        A2[regimento_interno_structured.md]
        A3[Iniciativas.md]
        A4[indicadores_structured.md]
        A5[oms_unidade.md]
        A6[pta_descricao_structured.md]
        A7[padroes.md]
        A8[riscos_structured.md]
    end
    
    subgraph "Documentos de Contexto Geral"
        B1[diagnostico_iesgo_structured.md]
        B2[iesgo_structured.md]
        B3[diagnostico_imgg_structured.md]
        B4[imgg_structured.md]
        B5[estrutura_processos_structured.md]
        B6[estatuto_social_structured.md]
    end
    
    A1 --> A2 --> A3 --> A4 --> A5 --> A6 --> A7 --> A8
    B1 --> B2 --> B3 --> B4 --> B5 --> B6
```

### 🎯 Documentos para Unidades Específicas (8 documentos)
**Usados quando o usuário pergunta sobre uma unidade específica da MTI**

| Ordem | Documento | Propósito | Padrão de Busca |
|-------|-----------|-----------|-----------------|
| 1 | **colaborador_unidade_structured.md** | Colaboradores e responsáveis por unidade | `## Unidade: [NOME_EXATO]` |
| 2 | **regimento_interno_structured.md** | Competências e atribuições legais | `## Unidade: [NOME_EXATO]` |
| 3 | **Iniciativas.md** | Iniciativas estratégicas da unidade | `## Unidade: [NOME_EXATO]` |
| 4 | **indicadores_structured.md** | Indicadores de desempenho | `## Unidade: [NOME_EXATO]` |
| 5 | **oms_unidade.md** | Oportunidades de melhoria (OMs) | `## Unidade: [NOME_EXATO]` |
| 6 | **pta_descricao_structured.md** | Ações do Plano de Trabalho Anual | `## Unidade: [NOME_EXATO]` |
| 7 | **padroes.md** | Padrões aplicáveis à unidade | `## Unidade: [NOME_EXATO]` |
| 8 | **riscos_structured.md** | Riscos mapeados | `## Unidade: [NOME_EXATO]` |

### 🏛️ Documentos de Contexto Geral (6 documentos)
**Fornecem contexto sobre governança e gestão da MTI**

| Documento | Propósito | Conteúdo Principal |
|-----------|-----------|-------------------|
| **diagnostico_iesgo_structured.md** | Diagnóstico detalhado iESGo | Análise completa dos indicadores |
| **iesgo_structured.md** | Resultados da avaliação iESGo | Pontuações e métricas de governança |
| **diagnostico_imgg_structured.md** | Diagnóstico detalhado IMGG | Análise de modernização |
| **imgg_structured.md** | Resultados da avaliação IMGG | Pontuações de gestão governamental |
| **estrutura_processos_structured.md** | Catálogo de processos | Fluxos organizacionais da MTI |
| **estatuto_social_structured.md** | Estrutura legal e organizacional | Documentação legal da empresa |

### 📊 Volume de Dados Disponíveis

<div align="center">

### 📈 **Estatísticas da Base de Conhecimento**

</div>

| Tipo de Dado | Quantidade | Detalhamento |
|--------------|------------|--------------|
| **📋 Iniciativas** | 163 | Estratégicas da MTI |
| **📊 Indicadores** | 168 | 58 operacionais, 4 táticos, 11 estratégicos, 84 Diretoria Executiva, 11 Governadoria |
| **🎯 Oportunidades de Melhoria** | 75 | OMs mapeadas |
| **📝 Ações PTA** | 175 | Plano de Trabalho Anual |
| **📏 Padrões** | 85 | Padrões aplicáveis |
| **⚠️ Riscos** | 178 | 9 conformidade, 109 operacionais, 50 estratégicos |

**📚 Total de Documentos**: 14 arquivos estruturados
**🔍 Vectorstores**: 14 especializados por tipo de documento

---

## 🔧 Configuração e Instalação

### 📋 Pré-requisitos

<div align="center">

### 🔧 **Requisitos do Sistema**

</div>

| Componente | Versão Mínima | Descrição |
|------------|---------------|-----------|
| **🐳 Docker** | 20.10+ | Containerização da aplicação |
| **🐳 Docker Compose** | 2.0+ | Orquestração de serviços |
| **🐍 Python** | 3.10+ | Linguagem de programação |
| **📦 Poetry** | 1.4+ | Gerenciamento de dependências |
| **📝 Git** | 2.30+ | Controle de versão |
| **💾 RAM** | 8GB+ | Memória recomendada |
| **💿 Disco** | 10GB+ | Espaço livre |

### 🚀 Inicialização Rápida

#### 1. **Clone e Configuração Inicial**
```bash
# Clone o repositório
git clone <repository-url>
cd backend

# Configure as variáveis de ambiente
cp env.example .env
# Edite o arquivo .env com suas configurações
```

#### 2. **Inicialização com Docker**
```bash
# Inicie todos os serviços
docker-compose up -d

# Verifique o status dos serviços
docker-compose ps

# Visualize os logs
docker-compose logs -f api
```

#### 3. **Acesse a Aplicação**

<div align="center">

### 🌐 **URLs de Acesso**

</div>

| Serviço | URL | Descrição |
|---------|-----|-----------|
| **🚀 API Principal** | http://localhost:8000 | Endpoint principal da API |
| **📚 Swagger UI** | http://localhost:8000/docs | Documentação interativa |
| **📖 ReDoc** | http://localhost:8000/redoc | Documentação alternativa |
| **🔐 Keycloak Admin** | http://localhost:8080 | Console de administração |
| **🗄️ PostgreSQL** | localhost:5432 | Banco de dados |
| **📊 Health Check** | http://localhost:8000/ready | Status da aplicação |

### 🔧 Configuração Detalhada

#### 📁 Estrutura de Configuração

```mermaid
graph TD
    A[env.example] --> B[.env]
    B --> C[Configurações do Sistema]
    C --> D[API Settings]
    C --> E[Database Settings]
    C --> F[AI Settings]
    C --> G[Security Settings]
    
    D --> H[FastAPI Config]
    E --> I[PostgreSQL Config]
    F --> J[Gemini API Config]
    G --> K[Keycloak Config]
```





### 🔍 Verificação da Instalação

#### 1. **Health Check da API**
```bash
curl http://localhost:8000/api/v1/system/health
```

**Resposta Esperada:**
```json
{
  "status": "healthy",
  "timestamp": "2024-12-19T10:30:00Z",
  "version": "3.0.0",
  "services": {
    "database": "connected",
    "keycloak": "connected",
    "gemini": "connected"
  },
  "uptime": "00:15:30",
  "memory_usage": "45.2%",
  "active_connections": 12
}
```

#### 2. **Verificação do Banco de Dados**
```bash
# Conectar ao PostgreSQL
docker-compose exec db psql -U api_user -d ia_vector_db -c "SELECT version();"

# Verificar extensões
docker-compose exec db psql -U api_user -d ia_vector_db -c "SELECT * FROM pg_extension WHERE extname = 'vector';"
```

#### 3. **Verificação do Keycloak**
```bash
# Acessar console admin
# URL: http://localhost:8080
# Usuário: admin
# Senha: admin
```

### 🚨 Troubleshooting Comum

#### ❌ **Erro de Conexão com Banco**
```bash
# Verificar se o PostgreSQL está rodando
docker-compose ps db

# Verificar logs do banco
docker-compose logs db

# Reiniciar apenas o banco
docker-compose restart db
```

#### ❌ **Erro de API Key do Gemini**
```bash
# Verificar variável de ambiente
echo $GEMINI_API_KEY

# Verificar no arquivo .env
cat .env | grep GEMINI_API_KEY

# Testar conexão com Gemini
curl -X POST "http://localhost:8000/api/v1/system/health"
```

#### ❌ **Erro de Vectorstore**
```bash
# Verificar se as extensões estão instaladas
docker-compose exec db psql -U api_user -d ia_vector_db -c "SELECT * FROM pg_extension;"

# Instalar extensão vector se necessário
docker-compose exec db psql -U api_user -d ia_vector_db -c "CREATE EXTENSION IF NOT EXISTS vector;"
```



---

## 🌐 APIs e Endpoints

<div align="center">

### 🔗 **Arquitetura de Endpoints**

</div>

### 📊 Diagrama de Endpoints

```mermaid
graph TB
    subgraph "Authentication Layer"
        A1[POST /auth/api-token]
        A2[POST /auth/validate]
        A3[POST /auth/keycloak-exchange]
    end
    
    subgraph "Chat Layer"
        C1[POST /chat/test]
        C2[POST /chat/multi]
    end
    
    subgraph "Pipeline Configs"
        PC1[GET /pipeline-configs/]
        PC2[GET /pipeline-configs/{type}]
        PC3[PUT /pipeline-configs/{type}]
        PC4[POST /pipeline-configs/reset]
    end
    
    subgraph "System Operations"
        S1[POST /system/reindex]
        S2[POST /system/force-reindex]
        S3[GET /system/vectorstore-status]
    end
    
    subgraph "Tools Management"
        T1[GET /tools/web-search/config]
        T2[POST /tools/web-search/test]
        T3[GET /tools/reflection/config]
        T4[POST /tools/reflection/test]
    end
    
    subgraph "Retriever Configs"
        RC1[GET /configs/retrievers]
        RC2[GET /configs/retrievers/{section}]
        RC3[PUT /configs/retrievers/{section}]
    end
    
    subgraph "Health Checks"
        H1[GET /]
        H2[GET /ready]
        H3[GET /live]
    end
    
    A1 --> C2
    A2 --> C2
    A3 --> C2
    C2 --> PC1
    C2 --> T1
    C2 --> S1
    C2 --> RC1
```

### 🔐 Autenticação e Segurança

<div align="center">

### 🛡️ **Sistema de Autenticação**

</div>

| Endpoint | Método | Descrição | Autenticação |
|----------|--------|-----------|--------------|
| `/auth/api-token` | POST | Criar token JWT para API | Não requerida |
| `/auth/validate` | POST | Validar token JWT | Não requerida |
| `/auth/keycloak-exchange` | POST | Trocar token Keycloak por JWT interno | Token Keycloak |

**Fluxo de Autenticação:**
1. Usuário obtém token via `/auth/api-token` ou `/auth/keycloak-exchange`
2. Sistema retorna access_token JWT
3. Token é validado via `/auth/validate`
4. Token é usado em requisições autenticadas

### 💬 Sistema de Chat

<div align="center">

### 🤖 **Endpoints de Conversação**

</div>

| Endpoint | Método | Descrição | Parâmetros |
|----------|--------|-----------|------------|
| `/chat/test` | POST | Teste do pipeline sem autenticação | `pergunta`, `session_id`, `use_web_search`, `use_reflection` |
| `/chat/multi` | POST | Chat com todos os vectorstores | `pergunta`, `session_id`, `use_web_search`, `use_reflection` |

**Características do Chat:**
- **Streaming**: Respostas em tempo real
- **Multi-Vectorstore**: Utiliza todos os vectorstores disponíveis
- **Web Search**: Busca complementar na internet
- **Reflection**: Análise profunda para perguntas complexas

### ⚙️ Configurações do Pipeline

| Endpoint | Método | Descrição | Funcionalidade |
|----------|--------|-----------|----------------|
| `/pipeline-configs/` | GET | Listar configurações do pipeline | Todas as configurações ativas |
| `/pipeline-configs/{type}` | GET | Obter configuração específica | Configuração por tipo |
| `/pipeline-configs/{type}` | PUT | Atualizar configuração | Modificar parâmetros |
| `/pipeline-configs/reset` | POST | Resetar para padrões | Voltar às configurações padrão |

**Tipos de Pipeline:**
- **multi_vectorstore**: Configuração principal do pipeline RAG
- **iniciativas**: Configurações específicas para iniciativas
- **indicadores**: Configurações específicas para indicadores
- **riscos**: Configurações específicas para riscos
- **oms**: Configurações específicas para OMs
- **pta**: Configurações específicas para PTA
- **padroes**: Configurações específicas para padrões

**Parâmetros de Configuração:**
- **model**: Modelo Gemini (ex: "gemini-2.0-flash-exp")
- **temperature**: Temperatura de geração (0.0-1.0)
- **max_output_tokens**: Máximo de tokens de saída
- **k**: Número de documentos recuperados
- **fetch_k**: Número de documentos buscados
- **rerank_top_n**: Número de documentos para reranking
- **use_reranker**: Habilitar reranking
- **search_type**: Tipo de busca (mmr, similarity)

### 🛠️ Ferramentas Avançadas

| Endpoint | Método | Descrição | Funcionalidade |
|----------|--------|-----------|----------------|
| `/tools/web-search/config` | GET | Configurações da busca na web | Status, provedor, parâmetros |
| `/tools/web-search/test` | POST | Testar busca na web | Query específica |
| `/tools/reflection/config` | GET | Configurações da reflexão | Status, passos de pensamento |
| `/tools/reflection/test` | POST | Testar reflexão | Pergunta específica |

**Ferramentas Disponíveis:**
- **Web Search**: Busca em tempo real com Serper API
- **Reflection**: Análise profunda com múltiplos passos de pensamento
- **Config Management**: Gerenciamento dinâmico de configurações

### 🔧 Configurações dos Retrievers

| Endpoint | Método | Descrição | Funcionalidade |
|----------|--------|-----------|----------------|
| `/configs/retrievers` | GET | Listar configurações dos retrievers | Todas as seções |
| `/configs/retrievers/{section}` | GET | Obter configuração específica | Configuração por seção |
| `/configs/retrievers/{section}` | PUT | Atualizar configuração | Modificar parâmetros |

**Seções Disponíveis:**
- **iniciativas**: Configurações para iniciativas estratégicas
- **indicadores**: Configurações para indicadores de desempenho
- **riscos**: Configurações para riscos organizacionais
- **oms**: Configurações para oportunidades de melhoria
- **pta**: Configurações para plano de trabalho anual
- **padroes**: Configurações para padrões aplicáveis

### 🏥 Sistema e Monitoramento

| Endpoint | Método | Descrição | Funcionalidade |
|----------|--------|-----------|----------------|
| `/system/reindex` | POST | Reindexar base de conhecimento | Processo assíncrono |
| `/system/force-reindex` | POST | Reindexação forçada | Recriar todos os vectorstores |
| `/system/vectorstore-status` | GET | Status dos vectorstores | Documentos disponíveis |
| `/` | GET | Health check | Status da API |
| `/ready` | GET | Readiness check | API pronta para requisições |
| `/live` | GET | Liveness check | API viva e respondendo |

**Operações do Sistema:**
- **Reindexação**: Recriar vectorstores a partir dos documentos
- **Status**: Verificar disponibilidade de documentos
- **Health Checks**: Monitoramento de saúde da API

### 📋 Exemplos de Uso

<div align="center">

### 🚀 **Exemplos Práticos de API**

</div>

#### 🔐 Criar Token JWT
```bash
curl -X POST "http://localhost:8000/auth/api-token" \
  -H "Content-Type: application/json" \
  -d '{"username": "user@mti.mt.gov.br", "password": "password", "roles": ["user"]}'
```

#### 💬 Chat com IA
```bash
curl -X POST "http://localhost:8000/chat/multi" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"pergunta": "Me fale sobre a unidade GADP", "use_web_search": true, "use_reflection": false}'
```

#### ⚙️ Configurar Pipeline
```bash
curl -X PUT "http://localhost:8000/pipeline-configs/iniciativas" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"k": 10, "fetch_k": 25, "rerank_top_n": 3}'
```

#### 🔍 Testar Busca na Web
```bash
curl -X POST "http://localhost:8000/tools/web-search/test" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "iESGo framework governança pública", "num_results": 3}'
```

#### 🔧 Configurar Retriever
```bash
curl -X PUT "http://localhost:8000/configs/retrievers/iniciativas" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"k": 8, "fetch_k": 20, "search_type": "mmr", "use_reranker": true}'
```

#### 🏥 Reindexar Base
```bash
curl -X POST "http://localhost:8000/system/reindex" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## 🧠 Funcionalidades de IA Avançadas

<div align="center">

### 🧠 **Sistema de Inteligência Artificial**

</div>

### 🔍 Sistema de Recuperação RAG (Retrieval-Augmented Generation)

```mermaid
graph TB
    subgraph "Input"
        Query[Consulta do Usuário]
    end
    
    subgraph "RAG Pipeline"
        Embed[Embedding Generation]
        Search[Vector Search]
        Rerank[Reranking]
        Context[Context Assembly]
    end
    
    subgraph "Vectorstores"
        V1[Iniciativas Vectorstore]
        V2[Indicadores Vectorstore]
        V3[Riscos Vectorstore]
        V4[OMs Vectorstore]
        V5[PTA Vectorstore]
        V6[Padrões Vectorstore]
    end
    
    subgraph "Output"
        Response[Resposta Gerada]
    end
    
    Query --> Embed
    Embed --> Search
    Search --> V1
    Search --> V2
    Search --> V3
    Search --> V4
    Search --> V5
    Search --> V6
    V1 --> Rerank
    V2 --> Rerank
    V3 --> Rerank
    V4 --> Rerank
    V5 --> Rerank
    V6 --> Rerank
    Rerank --> Context
    Context --> Response
```

#### 🎯 Características do Sistema RAG Real

**🏗️ Arquitetura de Retrievers:**
- **14 Vectorstores Especializados**: Um para cada tipo de documento da MTI
- **Parallel Retrieval**: Busca simultânea em todos os vectorstores
- **Safe Invocation**: Tratamento seguro de retrievers vazios ou não configurados
- **Context Combination**: Combinação inteligente de contextos de múltiplas fontes

**🔍 Processo de Recuperação:**
- **Multi-Vectorstore Query**: Consulta paralela a todos os vectorstores disponíveis
- **Context Assembly**: Montagem inteligente de contexto combinando resultados
- **Error Handling**: Tratamento robusto de falhas em retrievers individuais
- **Logging Detalhado**: Rastreamento completo do processo de recuperação

**📊 Vectorstores Disponíveis:**
- **iniciativas_contexto**: Iniciativas estratégicas da MTI
- **indicadores_contexto**: Indicadores de desempenho
- **riscos_contexto**: Riscos organizacionais
- **oms_contexto**: Oportunidades de melhoria
- **pta_contexto**: Plano de Trabalho Anual
- **padroes_contexto**: Padrões aplicáveis
- **iesgo_contexto**: Resultados iESGo
- **imgg_contexto**: Resultados IMGG
- **diagnostico_iesgo_contexto**: Diagnóstico iESGo
- **diagnostico_imgg_contexto**: Diagnóstico IMGG
- **estatuto_social_contexto**: Estatuto social
- **estrutura_processos_contexto**: Estrutura de processos
- **regimento_interno_contexto**: Regimento interno
- **gerentes_contexto**: Informações de gerentes

**⚙️ Configurações por Seção:**
- **MMR (Maximal Marginal Relevance)**: Algoritmo padrão para diversidade
- **Reranking Inteligente**: Reordenação de resultados para melhor relevância
- **Configuração Dinâmica**: Parâmetros específicos por tipo de documento
- **Busca por Metadados**: Sistema de busca por `## Unidade: [NOME_EXATO]`

### 💭 Sistema de Memória de Conversas

```mermaid
graph LR
    subgraph "Memory Management"
        A[Conversation Input]
        B[Memory Retrieval]
        C[Context Assembly]
        D[Memory Storage]
    end
    
    subgraph "Database"
        E[(PostgreSQL)]
        F[Conversation History]
        G[Session Data]
    end
    
    subgraph "Processing"
        H[Summarization]
        I[Truncation]
        J[Context Management]
    end
    
    A --> B
    B --> E
    E --> F
    F --> C
    C --> H
    H --> I
    I --> J
    J --> D
    D --> E
```

#### 🧠 Características da Memória Real

**🏗️ Arquitetura de Memória:**
- **Database Memory Handler**: Gerenciamento persistente via PostgreSQL
- **Session-Based Memory**: Controle de sessões por usuário
- **Memory Building**: Construção inteligente de contexto histórico
- **Conversation History**: Armazenamento completo de histórico de conversas

**💾 Implementação da Memória:**
- **PostgreSQL Storage**: Armazenamento persistente em banco de dados
- **Message Tracking**: Rastreamento de mensagens por sessão
- **Memory Assembly**: Montagem inteligente de contexto para prompts
- **History Limit**: Limite de 20 mensagens por sessão para otimização

**🔄 Processo de Memória:**
- **Session Management**: Controle de sessões únicas por usuário
- **Memory Retrieval**: Recuperação inteligente de contexto histórico
- **Context Building**: Construção de contexto otimizado para prompts
- **Memory Storage**: Salvamento automático de novas mensagens

**⚡ Otimizações:**
- **Context Optimization**: Otimização de contexto para economia de tokens
- **Session Tracking**: Rastreamento eficiente de sessões
- **Error Handling**: Tratamento robusto de falhas de memória
- **Performance**: Consultas otimizadas ao banco de dados

### 🔄 Pipeline de Processamento de IA

```mermaid
flowchart TD
    A[Input: User Query] --> B[Enhanced Memory Pipeline]
    B --> C[Session Management]
    C --> D[Database Memory Handler]
    D --> E[Build Memory for Prompt]
    
    E --> F[Multi-Vectorstore Retrieval]
    F --> G[Iniciativas Retriever]
    F --> H[Indicadores Retriever]
    F --> I[Riscos Retriever]
    F --> J[OMs Retriever]
    F --> K[PTA Retriever]
    F --> L[Padrões Retriever]
    F --> M[Context Documents Retrievers]
    
    G --> N[Combine Contexts]
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
    
    N --> O{Use Web Search?}
    O -->|Yes| P[Web Search Enhancement]
    O -->|No| Q[Base Context]
    
    N --> R{Use Reflection?}
    R -->|Yes| S[Reflection Enhancement]
    R -->|No| T[Base Context]
    
    P --> U[Enhanced Context]
    Q --> U
    S --> U
    T --> U
    
    U --> V[XML Prompt Template]
    V --> W[Google Gemini 2.5 Pro]
    W --> X[Response Generation]
    X --> Y[Save to Database Memory]
    Y --> Z[Return Response]
```

#### ⚙️ Características do Pipeline Real

**🏗️ Arquitetura do Pipeline:**
- **Enhanced Memory Pipeline**: Pipeline otimizado com memória PostgreSQL
- **Multi-Vectorstore Retrieval**: Consulta paralela a todos os vectorstores
- **Database Memory Handler**: Gerenciamento persistente de conversas
- **Session Management**: Controle de sessões por usuário

**🔍 Processo de Recuperação:**
- **14 Vectorstores**: Um para cada tipo de documento da MTI
- **Parallel Retrieval**: Busca simultânea em todos os vectorstores
- **Context Combination**: Combinação inteligente de contextos
- **Safe Invocation**: Tratamento seguro de retrievers vazios

**🛠️ Ferramentas Integradas:**
- **Web Search**: Busca complementar com Serper API (4 resultados)
- **Reflection**: Análise profunda com 5 passos de pensamento
- **Configurable Tools**: Ativação condicional baseada em parâmetros

**🧠 Memória e Contexto:**
- **PostgreSQL Memory**: Armazenamento persistente de conversas
- **Memory Building**: Construção inteligente de contexto histórico
- **Session Tracking**: Rastreamento de sessões por usuário
- **Context Assembly**: Montagem otimizada de contexto

**⚡ Performance e Configuração:**
- **LangSmith Tracing**: Rastreamento completo de execução
- **Config Manager**: Gerenciamento dinâmico de configurações
- **Error Handling**: Tratamento robusto de falhas
- **Timeout Management**: Timeout de 300s com 5 retries

### 🛠️ Ferramentas Avançadas de IA

#### 🔍 Web Search Tool
**Propósito**: Buscar informações complementares na web usando Serper API
**Implementação**: `enhance_context_with_web_search()` em `utils.py`

**Quando usar**:
- Frameworks externos (iESGo, IMGG, COBIT, ITIL)
- Melhores práticas e regulamentações
- Tecnologias emergentes no setor público
- Benchmarks e maturidade organizacional

**Estratégia de Implementação**:
1. **Configuração**: Serper API com timeout configurável
2. **Resultados**: Limitação a 4 resultados para economia de tokens
3. **Contexto**: Enriquecimento do contexto original com dados da web
4. **Integração**: Combinação inteligente com contexto base
5. **Citação**: Sempre citar fontes quando usar informações da web

**Parâmetros de Configuração**:
- **provider**: "serper" (provedor de busca)
- **num_results**: 4 (padrão)
- **timeout**: 30 segundos
- **keywords**: Palavras-chave que ativam busca automática

#### 🧠 Reflection Tool
**Propósito**: Análise profunda e reflexiva para perguntas complexas
**Implementação**: `enhance_response_with_reflection()` em `utils.py`

**Quando usar**:
- Perguntas com múltiplas variáveis
- Análises comparativas entre unidades
- Diagnósticos organizacionais
- Recomendações estratégicas baseadas em múltiplas fontes

**Processo de Implementação**:
1. **Análise Contextual da MTI** - Compreensão do contexto organizacional
2. **Mapeamento de Documentos** - Identificação de documentos relevantes
3. **Análise de Frameworks** - Compreensão dos frameworks iESGo e IMGG
4. **Síntese Estratégica** - Integração de informações
5. **Estruturação da Resposta** - Organização seguindo padrões da MTI

**Parâmetros de Configuração**:
- **thinking_steps**: 3-5 passos de pensamento (padrão: 3)
- **keywords**: Palavras-chave que ativam reflexão automática
- **force_reflection**: Forçar reflexão independente da análise automática

### 📝 Sistema de Prompts XML Otimizado

#### 🏗️ Estrutura XML Inteligente
```xml
<system>
  <role>Consultor Sênior de Inteligência Estratégica da MTI</role>
  <function>Transformar dados em inteligência acionável</function>
  <organization_context>
    <!-- Contexto completo da MTI -->
  </organization_context>
  <metadata_specification>
    <!-- Especificação de metadados para busca -->
  </metadata_specification>
  <knowledge_base>
    <!-- Base de conhecimento estruturada -->
  </knowledge_base>
  <search_strategy>
    <!-- Estratégias de busca organizadas -->
  </search_strategy>
  <response_formats>
    <!-- Formatos de resposta padronizados -->
  </response_formats>
  <critical_rules>
    <!-- Regras críticas numeradas -->
  </critical_rules>
</system>
```

#### 🎯 Benefícios do XML
- **Tags Semânticas**: Facilita compreensão da IA
- **Estrutura Hierárquica**: Organização clara e lógica
- **Manutenibilidade**: Fácil modificação e atualização
- **Performance**: Otimização de tokens e processamento
- **Contexto Organizacional**: Informações completas da MTI integradas

---

## 📊 Monitoramento e Observabilidade

<div align="center">

### 📈 **Sistema de Monitoramento e Observabilidade**

</div>

### 📈 Sistema de Monitoramento

```mermaid
graph TB
    subgraph "Application Layer"
        API[FastAPI Application]
        AI[AI Pipeline]
        DB[Database Operations]
    end
    
    subgraph "Monitoring Tools"
        LangSmith[LangSmith Tracing]
        Logs[Structured Logging]
        Metrics[System Metrics]
        Health[Health Checks]
    end
    
    subgraph "Observability"
        Tracing[Request Tracing]
        Performance[Performance Metrics]
        Errors[Error Tracking]
        Alerts[Alerting System]
    end
    
    API --> LangSmith
    AI --> LangSmith
    DB --> Logs
    API --> Metrics
    API --> Health
    LangSmith --> Tracing
    Logs --> Errors
    Metrics --> Performance
    Errors --> Alerts
```

### 📈 LangSmith Integration

#### 🎯 Funcionalidades
- **Tracing**: Rastreamento completo de execução de prompts
- **Performance**: Métricas de latência e throughput em tempo real
- **Debugging**: Análise detalhada de execuções com visualização
- **Project Management**: Organização por projetos e versões

#### 📊 Métricas Coletadas
- **Token Usage**: Consumo de tokens por requisição
- **Response Time**: Tempo de resposta por tipo de consulta
- **Error Rates**: Taxa de erros e tipos de falhas
- **Cost Tracking**: Custo por requisição e por dia

#### 🔧 Configuração
```env
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=ia-markdown-mti
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
```

### 📝 Sistema de Logging Estruturado

#### 🏗️ Arquitetura de Logs

```mermaid
graph LR
    subgraph "Log Sources"
        A[API Requests]
        B[AI Operations]
        C[Database Queries]
        D[Authentication]
    end
    
    subgraph "Log Processing"
        E[Structured JSON]
        F[Log Levels]
        G[Context Enrichment]
        H[Performance Data]
    end
    
    subgraph "Log Storage"
        I[File System]
        J[Docker Logs]
        K[Centralized Logging]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    H --> J
    H --> K
```

#### 📋 Níveis de Log
- **DEBUG**: Informações detalhadas para desenvolvimento
- **INFO**: Informações gerais sobre operações
- **WARNING**: Avisos sobre situações não críticas
- **ERROR**: Erros que não impedem o funcionamento
- **CRITICAL**: Erros críticos que afetam o sistema

#### 📊 Informações de Contexto
- **Request ID**: Identificador único da requisição
- **User ID**: Identificador do usuário
- **Session ID**: Identificador da sessão de chat
- **Operation Type**: Tipo de operação (chat, search, etc.)
- **Performance Data**: Tempo de execução, uso de recursos

### 🔍 Health Checks e Métricas

#### 🏥 Endpoints de Monitoramento

| Endpoint | Método | Descrição | Retorno |
|----------|--------|-----------|---------|
| `/api/v1/system/health` | GET | Health check geral | Status dos serviços |
| `/api/v1/system/info` | GET | Informações do sistema | Versão, configurações |
| `/api/v1/system/metrics` | GET | Métricas detalhadas | Performance, recursos |

#### 📊 Métricas Coletadas

**Performance Metrics:**
- **Response Time**: Tempo médio de resposta por endpoint
- **Throughput**: Requisições por segundo
- **Error Rate**: Taxa de erros por endpoint
- **Success Rate**: Taxa de sucesso por operação

**Resource Metrics:**
- **CPU Usage**: Uso de CPU por container
- **Memory Usage**: Uso de memória RAM
- **Disk Usage**: Uso de espaço em disco
- **Network I/O**: Tráfego de rede

**AI Metrics:**
- **Token Usage**: Tokens consumidos por requisição
- **Model Calls**: Chamadas para modelos de IA
- **Vector Search**: Operações de busca em vectorstore
- **Memory Operations**: Operações de memória de conversas

**Database Metrics:**
- **Connection Pool**: Pool de conexões ativas
- **Query Performance**: Tempo de execução de queries
- **Vector Operations**: Operações de busca vetorial
- **Transaction Rate**: Taxa de transações

### 🚨 Sistema de Alertas

#### 📋 Alertas Configurados
- **High Error Rate**: Taxa de erro > 5%
- **High Response Time**: Tempo de resposta > 10s
- **Database Connection Issues**: Falhas de conexão com banco
- **AI Service Unavailable**: Serviços de IA indisponíveis
- **Memory Usage High**: Uso de memória > 80%
- **Disk Space Low**: Espaço em disco < 10%

#### 🔔 Canais de Alerta
- **Email**: Alertas críticos por email
- **Slack**: Notificações em tempo real
- **Dashboard**: Interface de monitoramento
- **Logs**: Registro de alertas nos logs

### 📈 Dashboards de Monitoramento

#### 🎯 Métricas Principais
- **System Health**: Status geral do sistema
- **Performance Overview**: Visão geral de performance
- **AI Operations**: Operações de IA em tempo real
- **User Activity**: Atividade dos usuários
- **Error Tracking**: Rastreamento de erros

#### 📊 Visualizações Disponíveis
- **Real-time Charts**: Gráficos em tempo real
- **Historical Data**: Dados históricos de performance
- **Heat Maps**: Mapas de calor de uso
- **Alert History**: Histórico de alertas
- **Service Dependencies**: Dependências entre serviços

---



---

## 🔄 Desenvolvimento

<div align="center">

### 👨‍💻 **Guia de Desenvolvimento**

</div>

### 📁 Estrutura de Desenvolvimento

```
src/
├── ai/                    # Lógica de IA
│   ├── memory/           # Gerenciamento de memória
│   ├── pipeline/         # Pipeline de processamento
│   ├── prompt/           # Templates de prompts
│   ├── retriever/        # Sistema de recuperação
│   └── tools/            # Ferramentas de IA
├── api/                  # API REST
│   ├── routers/          # Endpoints da API
│   ├── schemas/          # Modelos Pydantic
│   └── utils/            # Utilitários da API
├── core/                 # Núcleo do sistema
└── data/                 # Camada de dados
    └── vectorstore/      # Gerenciamento de vetores
```

### 🛠️ Comandos de Desenvolvimento

```bash
# Instalar dependências
poetry install

# Executar em modo desenvolvimento
poetry run uvicorn src.api.main:app --reload

# Executar migrações
alembic upgrade head

# Formatação de código
black src/
isort src/

# Verificação de tipos
mypy src/

# Linting
flake8 src/
```

---

## 🚀 Deploy e Produção



### ☸️ Kubernetes
- Configurações disponíveis em `config/kubernetes/`
- Deployment, Service, Ingress configurados
- Horizontal Pod Autoscaler para escalabilidade

### 🔧 Configurações de Produção
- **Environment**: Configurar para `production`
- **Logging**: Ajustar nível para `INFO` ou `WARNING`
- **Security**: Configurar secrets adequadamente
- **Monitoring**: Habilitar métricas e health checks

---

## 📋 Checklist de Desenvolvimento

<div align="center">

### ✅ **Checklist de Qualidade**

</div>

### ✅ Antes de Commitar
- [ ] Código formatado com Black
- [ ] Imports organizados com isort
- [ ] Tipos verificados com mypy
- [ ] Linting aprovado com flake8
- [ ] Documentação atualizada

### ✅ Antes de Fazer Deploy
- [ ] Variáveis de ambiente configuradas
- [ ] Migrações executadas
- [ ] Configurações de IA validadas
- [ ] Health checks funcionando

---

## 🆘 Troubleshooting

<div align="center">

### 🔧 **Solução de Problemas**

</div>

### Problemas Comuns

**❌ Erro de Conexão com Banco**
```bash
# Verificar se o PostgreSQL está rodando
docker-compose ps db

# Verificar logs
docker-compose logs db
```

**❌ Erro de API Key do Gemini**
```bash
# Verificar variável de ambiente
echo $GEMINI_API_KEY

# Verificar no arquivo .env
cat .env | grep GEMINI_API_KEY
```

**❌ Erro de Vectorstore**
```bash
# Verificar se as extensões estão instaladas
docker-compose exec db psql -U api_user -d ia_vector_db -c "SELECT * FROM pg_extension;"
```

---

## 📞 Suporte e Contato

<div align="center">

### 👥 **Equipe e Suporte**

</div>

### 👥 Equipe de Desenvolvimento

| Função | Nome | Contato | Responsabilidades |
|--------|------|---------|-------------------|
| **Desenvolvedor Principal** | Matheus Lobo Camara - matheuscamara@mti.mt.gov.br | DTIC - socratesbarros@mti.mt.gov.br | Arquitetura, IA, Backend, Frontend |
| **Desenvolvedor** | DTIC | socratesbarros@mti.mt.gov.br | Arquitetura, IA, Backen, Frontend |
| **DevOps Engineer** | João Chiroli | joaochiroli@mti.mt.gov.br | Infraestrutura, Deploy, Monitoramento |
| **DevOps Engineer** | Rodrigo Godoy | rodrigolima@mti.mt.gov.br | Infraestrutura, Deploy, Monitoramento |

### 📚 Documentação e Recursos

| Recurso | URL | Descrição |
|---------|-----|-----------|
| **API Documentation** | http://localhost:8000/docs | Swagger UI - Documentação interativa |
| **ReDoc Documentation** | http://localhost:8000/redoc | Documentação alternativa da API |
| **LangSmith Dashboard** | https://smith.langchain.com | Monitoramento de IA e prompts |
| **GitLab Repository** | [Repository URL] | Código fonte e issues |
| **Confluence** | [Confluence URL] | Documentação técnica detalhada |

### 🐛 Reportar Issues e Bugs

#### 📋 Template para Issues
```markdown
## 🐛 Descrição do Bug
[Descreva o problema de forma clara e concisa]

## 🔄 Passos para Reproduzir
1. [Passo 1]
2. [Passo 2]
3. [Passo 3]

## ✅ Comportamento Esperado
[Descreva o que deveria acontecer]

## ❌ Comportamento Atual
[Descreva o que está acontecendo]

## 📊 Informações do Ambiente
- **Versão**: 3.0.0
- **Ambiente**: [Development/Staging/Production]
- **Sistema Operacional**: [Windows/Linux/Mac]
- **Navegador**: [Chrome/Firefox/Safari] (se aplicável)

## 📝 Logs e Screenshots
[Inclua logs relevantes e screenshots se necessário]

## 🔍 Contexto Adicional
[Qualquer informação adicional que possa ajudar]
```

#### 🚨 Issues Críticas
Para issues críticas que afetam produção:
1. **Email direto**: matheuscamara@mti.mt.gov.br
2. **Assunto**: [CRÍTICO] IA-MARKDOWN - [Descrição breve]
3. **Incluir**: Logs, screenshots, contexto completo

### 🤝 Contribuição para o Projeto

#### 📋 Processo de Contribuição
1. **Fork do repositório**
2. **Criar branch feature**: `feature/nome-da-feature`
3. **Desenvolver com testes**
4. **Executar checklist de qualidade**
5. **Criar Pull Request**
6. **Code Review obrigatório**
7. **Merge após aprovação**

#### 🎯 Diretrizes de Desenvolvimento
- **Código**: Seguir PEP 8 e convenções do projeto
- **Testes**: Manter cobertura mínima de 80%
- **Documentação**: Atualizar README e docstrings
- **Commits**: Usar conventional commits
- **Review**: Mínimo 1 aprovação para merge

### 📞 Canais de Comunicação

#### 💬 Comunicação Interna
- **Email**: matheuscamara@mti.mt.gov.br
- **Teams**: [Canal do Teams]
- **WhatsApp**: [Grupo de desenvolvimento]

#### 🆘 Suporte Técnico
- **Horário**: Segunda a Sexta, 8h às 18h
- **Resposta**: Máximo 24h para issues não críticas
- **Emergência**: 4h para issues críticas

### 📈 Roadmap e Planejamento

#### 🎯 Próximas Versões
- **v3.1.0**: Melhorias de performance
- **v3.2.0**: Novas funcionalidades de IA
- **v3.3.0**: Integração com novos sistemas
- **v4.0.0**: Refatoração completa da arquitetura

#### 📅 Cronograma
- **Sprints**: 2 semanas cada
- **Releases**: A cada 4 sprints
- **Hotfixes**: Conforme necessidade
- **Maintenance**: Mensal

### 🔐 Segurança e Compliance

#### 🛡️ Políticas de Segurança
- **Vulnerabilidades**: Reportar imediatamente
- **Credenciais**: Nunca commitar no código
- **Logs**: Não incluir dados sensíveis
- **Acesso**: Solicitar via processo formal

#### 📋 Compliance
- **LGPD**: Conformidade com proteção de dados
- **Auditoria**: Logs mantidos por 5 anos
- **Backup**: Diário automático
- **Recovery**: RTO < 4h, RPO < 1h

---

## 📄 Licença

<div align="center">

### 📋 **Informações do Projeto**

</div>

Este projeto é desenvolvido para o **Empresa Mato-Grossense de Tecnologia da Informação (MTI)** e é de uso interno governamental.

---

<div align="center">

**🤖 IA-MARKDOWN - Sistema de Inteligência Artificial com RAG**

*Desenvolvido pela equipe MTI*

*Última atualização: Setembro 2025* • *Versão: 3.0.0*

</div>