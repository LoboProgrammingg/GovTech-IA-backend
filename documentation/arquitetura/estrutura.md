# 📁 Estrutura Completa do Projeto IA-MARKDOWN

## 🏗️ Visão Geral da Arquitetura

```
IA-MARKDOWN/
├── 📄 Arquivos de Configuração
├── 🐳 Docker
├── 📚 Documentação
├── 🔧 Scripts
├── 🧪 Testes
├── 🗄️ Banco de Dados
└── 💻 Código Fonte (src/)
```

## 📄 Arquivos de Configuração (Raiz)

### 🔧 Configuração Principal
- `pyproject.toml` - Configuração Poetry e dependências
- `poetry.lock` - Lock file das dependências
- `Makefile` - Comandos para Linux/Mac
- `dev.bat` - Comandos para Windows
- `alembic.ini` - Configuração de migrações

### 🌍 Variáveis de Ambiente
- `.env` - Variáveis de ambiente (local)
- `env.example` - Exemplo de variáveis necessárias

### 📋 Configurações Específicas
- `pipeline_configs.json` - Configurações de pipeline
- `retriever_configs.json` - Configurações de retriever
- `.pre-commit-config.yaml` - Hooks do pre-commit
- `.gitignore` - Arquivos ignorados pelo Git

## 🐳 Docker

```
docker/
├── Dockerfile - Imagem principal
├── docker-compose.yml - Serviços de produção
├── docker-compose.dev.yml - Serviços de desenvolvimento
├── docker-compose.test.yml - Serviços de teste
├── .dockerignore - Arquivos ignorados no Docker
└── init-keycloak.sql - Inicialização do Keycloak
```

## 📚 Documentação

### Documentação para Embeddings (docs/)
```
docs/
├── colaborador_unidade_structured.md
├── diagnostico_iesgo_structured.md
├── diagnostico_imgg_structured.md
├── estatuto_social_structured.md
├── estrutura_processos_structured.md
├── iesgo_structured.md
├── imgg_structured.md
├── indicadores_structured.md
├── Iniciativas.md
├── oms_unidade.md
├── padroes.md
├── pta_descricao_structured.md
├── regimento_interno_structured.md
└── riscos_structured.md
```

### Documentação MkDocs (documentation/)
```
documentation/
├── index.md - Página inicial
├── guias/ - Guias de desenvolvimento
├── arquitetura/ - Documentação da arquitetura
├── api/ - Documentação da API
├── ia/ - Sistema de IA
├── dados/ - Sistema de dados
├── testes/ - Estratégia de testes
└── referencia/ - Comandos e configurações
```

## 🔧 Scripts

```
scripts/
├── dev.ps1 - Script PowerShell para Windows
├── dev.sh - Script Bash para Linux/Mac
├── consolidate_api.py - Consolidação da API
├── consolidate_api_files.py - Consolidação de arquivos
├── migrate_to_pgvector.py - Migração para pgvector
├── setup_pgvector.py - Configuração do pgvector
├── test_ia.sh - Testes de IA
└── cleanup_unused_files.py - Limpeza de arquivos
```

## 🧪 Testes

### Testes na Raiz
- `test_free_web_search.py`
- `test_intelligent_search.py`
- `test_langsmith.py`
- `test_simple_web_search.py`
- `test_unidade_completa.py`
- `test_unidade_search.py`
- `test_web_search_debug.py`
- `test_web_search_specific.py`

### Pasta de Testes Organizada
```
tests/
├── __init__.py
├── conftest.py - Configuração do pytest
├── test_api.py - Testes da API
├── test_web_search.py - Testes de busca web
├── test_ai/ - Testes de IA
└── test_data/ - Testes de dados
```

## 🗄️ Banco de Dados

### Migrações
```
alembic/
├── env.py - Configuração do ambiente
├── script.py.mako - Template de migração
├── README - Documentação
└── versions/
    └── 4c94ec8f144c_create_users_table.py
```

### Dados Vetoriais
```
database/
└── vector_data/
    ├── colaborador_unidade/
    ├── diagnostico_iesgo/
    ├── diagnostico_imgg/
    ├── estatuto_social/
    ├── estrutura_processos/
    ├── iesgo/
    ├── imgg/
    ├── indicadores/
    ├── iniciativas/
    ├── oms_unidade/
    ├── padroes/
    ├── pta_descricao/
    ├── regimento_interno/
    └── riscos/
```

## 💻 Código Fonte (src/)

### 🧠 Inteligência Artificial (ai/)
```
src/ai/
├── memory/ - Gerenciamento de memória
│   ├── compaction.py
│   ├── filters.py
│   ├── memory_handler.py
│   ├── summarization.py
│   └── truncation.py
├── pipeline/ - Pipeline de IA
│   ├── config_manager.py
│   ├── handler.py
│   ├── stream.py
│   └── utils.py
├── prompt/ - Templates de prompts
│   └── prompt_template.py
├── retriever/ - Sistema de recuperação
│   ├── config_manager.py
│   ├── default_configs.py
│   ├── prompts.py
│   ├── retrievers.py
│   └── section.py
└── tools/ - Ferramentas de IA
    ├── config.py
    └── web_search.py
```

### 🌐 API (api/)
```
src/api/
├── crud/ - Operações CRUD
│   ├── pipeline_crud.py
│   ├── prompt_crud.py
│   ├── retriever_crud.py
│   ├── template_crud.py
│   ├── token_crud.py
│   └── user_crud.py
├── routers/ - Endpoints da API
│   ├── auth.py
│   ├── chat.py
│   ├── contexts.py
│   ├── documents.py
│   ├── health.py
│   ├── pipelines.py
│   ├── prompts.py
│   ├── retrievers.py
│   ├── system.py
│   ├── templates.py
│   ├── tools.py
│   └── users.py
├── schemas/ - Schemas Pydantic
│   ├── chat.py
│   ├── context.py
│   ├── document.py
│   ├── pipeline.py
│   ├── prompt.py
│   ├── retriever.py
│   ├── system.py
│   ├── template.py
│   └── user.py
├── services/ - Serviços da API
├── tests/ - Testes da API
│   ├── conftest.py
│   ├── test_api.py
│   └── test_users.py
├── utils/ - Utilitários
│   └── responses.py
├── database.py - Configuração do banco
├── dependencies.py - Dependências FastAPI
├── keycloak.py - Integração Keycloak
├── main.py - Aplicação principal
├── models.py - Modelos SQLAlchemy
├── responses.py - Respostas padronizadas
├── security.py - Segurança
└── settings.py - Configurações da API
```

### ⚙️ Core (core/)
```
src/core/
├── config.py - Configurações principais
├── keycloak.py - Configuração Keycloak
└── security.py - Segurança centralizada
```

### 📊 Dados (data/)
```
src/data/
├── models/ - Modelos de dados
├── repositories/ - Repositórios
└── vectorstore/ - Sistema de vetores
    ├── ingestion.py - Ingestão de dados
    ├── metadata_split/ - Processadores de metadados
    │   ├── markdown_gerente.py
    │   ├── markdown_indicadores.py
    │   ├── markdown_padroes.py
    │   ├── markdown_processor_estatuto_social.py
    │   ├── markdown_processor_estrutura.py
    │   ├── markdown_processor_iniciativas.py
    │   ├── markdown_processor_oms.py
    │   ├── markdown_processor_pta.py
    │   ├── markdown_recursive.py
    │   ├── markdown_regimento.py
    │   └── markdown_riscos.py
    ├── processors/ - Processadores de documentos
    │   ├── markdown_gerente.py
    │   ├── markdown_indicadores.py
    │   ├── markdown_padroes.py
    │   ├── markdown_processor_estatuto_social.py
    │   ├── markdown_processor_estrutura.py
    │   ├── markdown_processor_iniciativas.py
    │   ├── markdown_processor_oms.py
    │   ├── markdown_processor_pta.py
    │   ├── markdown_recursive.py
    │   ├── markdown_regimento.py
    │   └── markdown_riscos.py
    ├── vector_data/ - Dados vetoriais
    │   ├── colaborador_unidade/
    │   ├── diagnostico_iesgo/
    │   ├── diagnostico_imgg/
    │   ├── estatuto_social/
    │   ├── estrutura_processos/
    │   ├── iesgo/
    │   ├── imgg/
    │   ├── indicadores/
    │   ├── iniciativas/
    │   ├── oms_unidade/
    │   ├── padroes/
    │   ├── pta_descricao/
    │   ├── regimento_interno/
    │   └── riscos/
    └── vectorstore_handler.py - Gerenciador de vetores
```

## 📊 Estatísticas do Projeto

- **Total de arquivos**: ~200+ arquivos
- **Pastas principais**: 15+
- **Módulos Python**: 50+
- **Testes**: 10+ arquivos de teste
- **Documentação**: 13+ arquivos markdown
- **Configurações**: 10+ arquivos de configuração

## 🎯 Características da Arquitetura

### ✅ Pontos Fortes
- **Arquitetura limpa** com separação clara de responsabilidades
- **Modularidade** com módulos bem organizados
- **Testes abrangentes** em múltiplas camadas
- **Documentação completa** para cada módulo
- **Configuração flexível** para diferentes ambientes
- **Docker completo** para containerização
- **Scripts de automação** para Windows e Linux

### 🔧 Ferramentas Utilizadas
- **FastAPI** para API REST
- **Poetry** para gerenciamento de dependências
- **SQLAlchemy** para ORM
- **Alembic** para migrações
- **Pytest** para testes
- **Docker** para containerização
- **LangChain** para IA
- **Google Gemini** para embeddings
- **PostgreSQL + pgvector** para vectorstore
- **Keycloak** para autenticação

### 📈 Escalabilidade
- **Microsserviços** preparados
- **Cache Redis** configurado
- **Rate limiting** implementado
- **Logging estruturado**
- **Monitoramento** preparado
- **Configuração** flexível

Esta estrutura demonstra um projeto **enterprise-grade** com boas práticas de desenvolvimento, arquitetura escalável e ferramentas modernas. 