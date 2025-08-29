# 🤖 IA-MARKDOWN - Sistema de Inteligência Artificial com RAG

## 📋 Visão Geral

O **IA-MARKDOWN** é um sistema avançado de Inteligência Artificial que utiliza técnicas de **RAG (Retrieval-Augmented Generation)** para fornecer respostas inteligentes baseadas em documentação estruturada. O sistema é desenvolvido para o **MTI (Ministério de Tecnologia e Inovação)** e utiliza múltiplos vectorstores para consultar diferentes tipos de documentação governamental.

### 🎯 Objetivo Principal
Fornecer um chatbot inteligente capaz de responder perguntas sobre documentação governamental do MTI, utilizando IA generativa com contexto específico e memória de conversas.

---

## 🏗️ Arquitetura do Sistema

### Stack Tecnológico Principal
- **Backend**: FastAPI (Python 3.10+)
- **IA/ML**: LangChain + Google Gemini 2.5 Pro
- **Banco de Dados**: PostgreSQL com PGVector
- **Autenticação**: Keycloak + JWT
- **Containerização**: Docker + Docker Compose
- **ORM**: SQLAlchemy + Alembic
- **Monitoramento**: LangSmith

### 🏛️ Estrutura Modular

```
backend/
├── 📁 src/
│   ├── 🧠 ai/           # Módulo de Inteligência Artificial
│   ├── 🌐 api/          # API REST FastAPI
│   ├── ⚙️ core/         # Configurações e núcleo
│   └── 💾 data/         # Camada de dados e vectorstore
├── 📁 docs/             # Documentação estruturada
├── 📁 api_config/       # Configurações de IA
└── 📁 config/           # Configurações do sistema
```

---

## 🚀 Tecnologias e Ferramentas

### 🤖 Inteligência Artificial
- **LangChain**: Framework para desenvolvimento de aplicações com LLMs
- **Google Gemini 2.5 Pro**: Modelo de linguagem principal
- **RAG (Retrieval-Augmented Generation)**: Técnica para respostas baseadas em contexto
- **Vector Embeddings**: PGVector para armazenamento de vetores

### 🌐 Backend e API
- **FastAPI**: Framework web moderno e rápido
- **SQLAlchemy**: ORM para banco de dados
- **Alembic**: Migrações de banco de dados
- **Pydantic**: Validação de dados e serialização
- **Uvicorn**: Servidor ASGI

### 🗄️ Banco de Dados
- **PostgreSQL**: Banco de dados principal
- **PGVector**: Extensão para armazenamento de vetores
- **Alembic**: Gerenciamento de migrações

### 🔐 Segurança e Autenticação
- **Keycloak**: Sistema de autenticação e autorização
- **JWT**: Tokens de autenticação
- **CORS**: Configuração de origens permitidas

### 🐳 Infraestrutura
- **Docker**: Containerização da aplicação
- **Docker Compose**: Orquestração de serviços
- **Poetry**: Gerenciamento de dependências Python

---

## 📚 Documentação Estruturada

O sistema trabalha com múltiplos tipos de documentação governamental:

### 📋 Tipos de Documentação
- **Iniciativas**: Projetos e iniciativas do MTI
- **IESGO**: Indicadores de Estratégia e Governança
- **IMGG**: Indicadores de Modernização e Gestão Governamental
- **Indicadores**: Métricas e KPIs
- **Diagnósticos**: Análises de IESGO e IMGG
- **OMS**: Organização e Métodos de Serviço
- **Padrões**: Normas e padrões institucionais
- **PTA**: Plano de Trabalho Anual
- **Riscos**: Gestão de riscos
- **Estatuto Social**: Documentação legal
- **Estrutura de Processos**: Fluxos organizacionais
- **Regimento Interno**: Normas internas
- **Gerentes**: Informações sobre gestores

---

## 🔧 Configuração e Instalação

### Pré-requisitos
- Docker e Docker Compose
- Python 3.10+
- Poetry (para desenvolvimento local)

### 🚀 Inicialização Rápida

1. **Clone o repositório**
```bash
git clone <repository-url>
cd backend
```

2. **Configure as variáveis de ambiente**
```bash
cp env.example .env
# Edite o arquivo .env com suas configurações
```

3. **Inicie os serviços**
```bash
docker-compose up -d
```

4. **Acesse a aplicação**
- API: http://localhost:8000
- Documentação: http://localhost:8000/docs
- Keycloak: http://localhost:8080

### 🔑 Variáveis de Ambiente Importantes

```env
# API Keys
GEMINI_API_KEY=your_gemini_api_key
SERPER_API_KEY=your_serper_api_key

# Banco de Dados
DATABASE_URL=postgresql+asyncpg://user:pass@db:5432/db_name

# Autenticação
ACCESS_TOKEN_SECRET_KEY=your_secret_key
REFRESH_TOKEN_SECRET_KEY=your_refresh_secret_key

# LangSmith (Opcional)
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_key
LANGSMITH_PROJECT=your_project_name
```

---

## 🌐 APIs Principais

### 🔐 Autenticação
- `POST /api/v1/auth/login` - Login de usuário
- `POST /api/v1/auth/refresh` - Renovação de token
- `POST /api/v1/auth/logout` - Logout

### 💬 Chat
- `POST /api/v1/chat/send` - Enviar mensagem
- `GET /api/v1/chat/sessions` - Listar sessões
- `GET /api/v1/chat/sessions/{session_id}` - Obter sessão específica
- `DELETE /api/v1/chat/sessions/{session_id}` - Deletar sessão

### 📄 Documentos
- `GET /api/v1/documents` - Listar documentos
- `POST /api/v1/documents/upload` - Upload de documento
- `GET /api/v1/documents/{doc_id}` - Obter documento específico

### ⚙️ Configurações
- `GET /api/v1/configs` - Obter configurações
- `PUT /api/v1/configs` - Atualizar configurações
- `GET /api/v1/pipeline-configs` - Configurações do pipeline
- `PUT /api/v1/pipeline-configs` - Atualizar pipeline

### 🛠️ Ferramentas
- `GET /api/v1/tools` - Listar ferramentas disponíveis
- `POST /api/v1/tools/web-search` - Busca na web
- `POST /api/v1/tools/reflection` - Reflexão sobre resposta

### 🏥 Sistema
- `GET /api/v1/system/health` - Health check
- `GET /api/v1/system/info` - Informações do sistema
- `GET /api/v1/system/metrics` - Métricas (se habilitado)

---

## 🧠 Funcionalidades de IA

### 🔍 Sistema de Recuperação (RAG)
- **Múltiplos Vectorstores**: Cada tipo de documento tem seu próprio vectorstore
- **MMR (Maximal Marginal Relevance)**: Algoritmo de busca para diversidade
- **Reranking**: Reordenação de resultados para melhor relevância
- **Configuração por Seção**: Parâmetros específicos para cada tipo de documento

### 💭 Memória de Conversas
- **Database Memory**: Armazenamento persistente de conversas
- **Context Management**: Gerenciamento inteligente de contexto
- **Summarization**: Resumo automático de conversas longas
- **Truncation**: Corte inteligente de contexto

### 🔄 Pipeline de Processamento
- **Streaming**: Respostas em tempo real
- **Reflection**: Capacidade de reflexão sobre respostas
- **Web Search**: Busca complementar na web
- **Error Handling**: Tratamento robusto de erros

### 🛠️ Ferramentas Avançadas
- **Web Search**: Busca em tempo real na internet
- **Reflection**: Análise e melhoria de respostas
- **Config Management**: Gerenciamento dinâmico de configurações

---

## 📊 Monitoramento e Observabilidade

### 📈 LangSmith Integration
- **Tracing**: Rastreamento de execução de prompts
- **Performance**: Métricas de latência e throughput
- **Debugging**: Análise detalhada de execuções
- **Project Management**: Organização por projetos

### 📝 Logging
- **Structured Logging**: Logs em formato JSON
- **Multiple Levels**: DEBUG, INFO, WARNING, ERROR
- **Contextual Information**: Informações de contexto em cada log
- **Performance Tracking**: Rastreamento de performance

---

## 🧪 Testes

### Executar Testes
```bash
# Testes unitários
pytest tests/unit/

# Testes de integração
pytest tests/integration/

# Testes completos com cobertura
pytest --cov=src --cov-report=html
```

### Tipos de Testes
- **Unit Tests**: Testes de unidades individuais
- **Integration Tests**: Testes de integração entre componentes
- **API Tests**: Testes de endpoints da API
- **AI Pipeline Tests**: Testes do pipeline de IA

---

## 🔄 Desenvolvimento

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

### 🐳 Docker Deployment
```bash
# Build da imagem
docker build -t ia-markdown-api .

# Executar com Docker Compose
docker-compose -f docker-compose.prod.yml up -d
```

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

### ✅ Antes de Commitar
- [ ] Código formatado com Black
- [ ] Imports organizados com isort
- [ ] Tipos verificados com mypy
- [ ] Linting aprovado com flake8
- [ ] Testes passando
- [ ] Documentação atualizada

### ✅ Antes de Fazer Deploy
- [ ] Variáveis de ambiente configuradas
- [ ] Migrações executadas
- [ ] Configurações de IA validadas
- [ ] Testes de integração passando
- [ ] Health checks funcionando

---

## 🆘 Troubleshooting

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

### 👥 Equipe de Desenvolvimento
- **Desenvolvedor Principal**: Matheus Câmara
- **Email**: matheuscamara@mti.mt.gov.br
- **Projeto**: IA-MARKDOWN v3.0.0

### 📚 Documentação Adicional
- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **LangSmith**: https://smith.langchain.com

### 🐛 Reportar Issues
- Use o sistema de issues do GitLab
- Inclua logs e contexto detalhado
- Especifique ambiente e versões

---

## 📄 Licença

Este projeto é desenvolvido para o **Ministério de Tecnologia e Inovação (MTI)** e é de uso interno governamental.

---

*Última atualização: Dezembro 2024*
*Versão: 3.0.0*