# Componentes da Arquitetura - IA-MARKDOWN

## 🏗️ Visão Geral dos Componentes

O IA-MARKDOWN é composto por vários componentes que trabalham em conjunto para fornecer um sistema de IA robusto e escalável.

## 🧠 Componentes de Inteligência Artificial

### 1. Pipeline de IA (`src/ai/pipeline/`)

O pipeline é o coração do sistema de IA, responsável por orquestrar todo o fluxo de processamento.

#### Componentes Principais:
- **`handler.py`**: Gerenciador principal do pipeline
- **`config_manager.py`**: Gerenciamento de configurações
- **`stream.py`**: Processamento em streaming
- **`utils.py`**: Utilitários do pipeline

#### Fluxo de Processamento:
```mermaid
graph TD
    A[Entrada] --> B[Análise de Intenção]
    B --> C[Seleção de Retriever]
    C --> D[Busca Vetorial]
    D --> E[Processamento LLM]
    E --> F[Geração de Resposta]
    F --> G[Saída]
```

### 2. Sistema de Memória (`src/ai/memory/`)

Gerencia o contexto e histórico das conversas para manter coerência.

#### Componentes:
- **`memory_handler.py`**: Gerenciador principal de memória
- **`compaction.py`**: Compressão de memória
- **`filters.py`**: Filtros de memória
- **`summarization.py`**: Sumarização de contexto
- **`truncation.py`**: Truncamento inteligente

### 3. Retrievers (`src/ai/retriever/`)

Sistema de recuperação de informações especializado.

#### Componentes:
- **`retrievers.py`**: Implementações dos retrievers
- **`config_manager.py`**: Configuração dos retrievers
- **`default_configs.py`**: Configurações padrão
- **`prompts.py`**: Prompts especializados
- **`section.py`**: Processamento de seções

### 4. Ferramentas de IA (`src/ai/tools/`)

Ferramentas auxiliares para expandir capacidades do sistema.

#### Componentes:
- **`web_search.py`**: Busca na web
- **`config.py`**: Configuração das ferramentas

## 🌐 Componentes da API

### 1. FastAPI (`src/api/`)

Framework web para construção da API REST.

#### Estrutura:
```
src/api/
├── main.py              # Aplicação principal
├── dependencies.py      # Dependências FastAPI
├── security.py          # Segurança e autenticação
├── database.py          # Configuração do banco
├── models.py            # Modelos SQLAlchemy
├── responses.py         # Respostas padronizadas
└── settings.py          # Configurações da API
```

### 2. Routers (`src/api/routers/`)

Endpoints organizados por funcionalidade.

#### Routers Disponíveis:
- **`auth.py`**: Autenticação e autorização
- **`chat.py`**: Endpoints de chat
- **`contexts.py`**: Gerenciamento de contexto
- **`documents.py`**: Upload e processamento de documentos
- **`health.py`**: Health checks
- **`pipelines.py`**: Gerenciamento de pipelines
- **`prompts.py`**: Gerenciamento de prompts
- **`retrievers.py`**: Configuração de retrievers
- **`system.py`**: Endpoints do sistema
- **`templates.py`**: Gerenciamento de templates
- **`tools.py`**: Ferramentas da API
- **`users.py`**: Gerenciamento de usuários

### 3. Schemas (`src/api/schemas/`)

Modelos Pydantic para validação de dados.

#### Schemas Principais:
- **`chat.py`**: Schemas de chat
- **`context.py`**: Schemas de contexto
- **`document.py`**: Schemas de documentos
- **`pipeline.py`**: Schemas de pipeline
- **`prompt.py`**: Schemas de prompts
- **`retriever.py`**: Schemas de retrievers
- **`system.py`**: Schemas do sistema
- **`template.py`**: Schemas de templates
- **`user.py`**: Schemas de usuários

### 4. CRUD (`src/api/crud/`)

Operações de banco de dados.

#### Operações Disponíveis:
- **`pipeline_crud.py`**: CRUD de pipelines
- **`prompt_crud.py`**: CRUD de prompts
- **`retriever_crud.py`**: CRUD de retrievers
- **`template_crud.py`**: CRUD de templates
- **`token_crud.py`**: CRUD de tokens
- **`user_crud.py`**: CRUD de usuários

## 📊 Componentes de Dados

### 1. Vectorstore (`src/data/vectorstore/`)

Sistema de armazenamento e busca vetorial.

#### Componentes Principais:
- **`vectorstore_handler.py`**: Gerenciador principal
- **`ingestion.py`**: Processamento de ingestão
- **`processors/`**: Processadores especializados
- **`metadata_split/`**: Divisão de metadados
- **`vector_data/`**: Dados vetoriais

### 2. Processadores (`src/data/vectorstore/processors/`)

Processadores especializados para diferentes tipos de documento.

#### Processadores Disponíveis:
- **`markdown_gerente.py`**: Processamento de documentos de gerentes
- **`markdown_indicadores.py`**: Processamento de indicadores
- **`markdown_padroes.py`**: Processamento de padrões
- **`markdown_processor_estatuto_social.py`**: Estatuto social
- **`markdown_processor_estrutura.py`**: Estrutura organizacional
- **`markdown_processor_iniciativas.py`**: Iniciativas
- **`markdown_processor_oms.py`**: OMS
- **`markdown_processor_pta.py`**: PTA
- **`markdown_recursive.py`**: Processamento recursivo
- **`markdown_regimento.py`**: Regimento interno
- **`markdown_riscos.py`**: Riscos

### 3. Repositórios (`src/data/repositories/`)

Padrão Repository para acesso a dados.

### 4. Modelos (`src/data/models/`)

Modelos de dados da aplicação.

## ⚙️ Componentes Core

### 1. Configuração (`src/core/`)

Configurações centrais do sistema.

#### Componentes:
- **`config.py`**: Configurações principais
- **`keycloak.py`**: Configuração Keycloak
- **`security.py`**: Segurança centralizada

## 🔧 Componentes de Infraestrutura

### 1. Docker

Containerização completa do sistema.

#### Arquivos:
- **`Dockerfile`**: Imagem principal
- **`docker-compose.dev.yml`**: Ambiente de desenvolvimento
- **`docker-compose.yml`**: Ambiente de produção
- **`docker-compose.test.yml`**: Ambiente de testes

### 2. Banco de Dados

#### PostgreSQL com pgvector:
- **Armazenamento**: Dados estruturados
- **Vetores**: Embeddings e busca vetorial
- **Migrações**: Alembic para versionamento

#### Redis:
- **Cache**: Respostas frequentes
- **Rate Limiting**: Controle de requisições
- **Sessões**: Dados temporários

### 3. Autenticação

#### Keycloak:
- **SSO**: Single Sign-On
- **OAuth2/OpenID Connect**: Protocolos de autenticação
- **Roles**: Controle de acesso baseado em roles

## 🔄 Interação entre Componentes

### Fluxo de Requisição:

```mermaid
graph TD
    A[Cliente] --> B[FastAPI]
    B --> C[Autenticação Keycloak]
    C --> D[Rate Limiting Redis]
    D --> E[Router Específico]
    E --> F[CRUD Operations]
    F --> G[Vectorstore Handler]
    G --> H[PostgreSQL + pgvector]
    H --> I[AI Pipeline]
    I --> J[LangChain]
    J --> K[Google Gemini]
    K --> L[Resposta]
    L --> M[Cache Redis]
    M --> N[Cliente]
```

### Comunicação Assíncrona:

- **FastAPI**: Processamento assíncrono
- **PostgreSQL**: Conexões assíncronas
- **Redis**: Operações assíncronas
- **LangChain**: Processamento assíncrono

## 📈 Escalabilidade dos Componentes

### Horizontal:
- **Load Balancing**: Preparado para múltiplas instâncias
- **Stateless**: Design sem estado
- **Cache Distribuído**: Redis para cache compartilhado

### Vertical:
- **Connection Pooling**: Pool de conexões otimizado
- **Memory Optimization**: Uso eficiente de memória
- **CPU Optimization**: Processamento otimizado

## 🔒 Segurança dos Componentes

### Autenticação:
- **Keycloak**: Centralizada e robusta
- **JWT Tokens**: Tokens seguros
- **Role-based Access**: Controle granular

### Dados:
- **Encryption**: Criptografia em trânsito
- **Validation**: Validação rigorosa
- **Sanitization**: Sanitização de entrada

## 🧪 Testabilidade dos Componentes

### Estratégia:
- **Unit Tests**: Testes unitários para cada componente
- **Integration Tests**: Testes de integração
- **E2E Tests**: Testes end-to-end
- **Mocking**: Mocks para dependências externas

### Cobertura:
- **90%+**: Cobertura de código
- **Critical Paths**: Todos os caminhos críticos
- **Error Handling**: Tratamento de erros

## 🎯 Benefícios da Arquitetura de Componentes

### ✅ Modularidade:
- **Componentes independentes**: Fácil manutenção
- **Interfaces claras**: Contratos bem definidos
- **Baixo acoplamento**: Mudanças isoladas

### ✅ Reutilização:
- **Componentes reutilizáveis**: Evita duplicação
- **Configuração flexível**: Adaptável a diferentes cenários
- **Extensibilidade**: Fácil adição de novos componentes

### ✅ Testabilidade:
- **Testes isolados**: Cada componente testável independentemente
- **Mocks simples**: Dependências fáceis de mockar
- **Cobertura completa**: Todos os componentes cobertos

---

Esta arquitetura de componentes fornece uma base sólida para crescimento e evolução do sistema, mantendo a qualidade e performance em todos os aspectos. 