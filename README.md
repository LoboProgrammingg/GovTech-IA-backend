# 🚀 IA-MARKDOWN - Sistema de IA para Documentação

Sistema completo de Inteligência Artificial para análise e consulta de documentação, construído com FastAPI, React, Keycloak e Docker.

## 🏗️ Arquitetura

```
IA-MARKDOWN/
├── 📄 Backend (FastAPI + Python)
├── 🎨 Frontend (React + TypeScript)
├── 🔐 Keycloak (Autenticação)
├── 🗄️ PostgreSQL + pgvector
├── ⚡ Redis (Cache)
└── 🐳 Docker (Containerização)
```

## 🚀 Início Rápido

### Pré-requisitos

- **Docker** e **Docker Compose**
- **Node.js** (para desenvolvimento local)
- **Python 3.12** (para desenvolvimento local)

### Produção (Recomendado)

```bash
# Clonar o repositório
git clone <repository-url>
cd IA-MARKDOWN

# Executar em produção
./scripts/start-production.sh    # Linux/Mac
scripts/start-production.bat     # Windows
```

### Desenvolvimento

```bash
# Backend
cd docker
docker-compose -f docker-compose.dev.yml up -d

# Frontend
cd frontend
npm install
npm run dev
```

## 📋 URLs de Acesso

| Serviço | URL | Descrição |
|---------|-----|-----------|
| **Frontend** | http://localhost:3000 | Interface principal |
| **API** | http://localhost:8000 | Backend FastAPI |
| **API Docs** | http://localhost:8000/docs | Documentação Swagger |
| **Keycloak** | http://localhost:8080 | Autenticação |
| **PgAdmin** | http://localhost:5050 | Gerenciamento PostgreSQL |

## 🔐 Credenciais

### Keycloak
- **Admin**: `admin` / `admin`
- **Usuário**: `admin` / `admin123`

### PostgreSQL
- **Usuário**: `api_user`
- **Senha**: `api_ia_mti`
- **Database**: `ia_vector_db`

### PgAdmin
- **Email**: `admin@example.com`
- **Senha**: `admin`

## 🎯 Funcionalidades

### 🤖 Chat com IA
- Conversação natural com documentos
- Busca na web opcional
- Histórico de conversas
- Múltiplos vectorstores

### 📚 Gestão de Documentos
- Upload de arquivos Markdown
- Processamento automático
- Indexação vetorial
- Busca semântica

### 👥 Gestão de Usuários
- Autenticação via Keycloak
- Roles e permissões
- Perfis personalizados
- Auditoria completa

### ⚙️ Configurações Avançadas
- Gestão de prompts
- Configuração de pipelines
- Ajuste de retrievers
- Monitoramento

## 🛠️ Tecnologias

### Backend
- **FastAPI** - Framework web moderno
- **SQLAlchemy** - ORM para banco de dados
- **LangChain** - Framework de IA
- **Google Gemini** - Modelo de IA
- **PostgreSQL + pgvector** - Vectorstore
- **Redis** - Cache e sessões

### Frontend
- **React 18** - Biblioteca de interface
- **TypeScript** - Tipagem estática
- **Tailwind CSS** - Framework CSS
- **Vite** - Build tool rápida
- **Keycloak JS** - Autenticação

### Infraestrutura
- **Docker** - Containerização
- **Keycloak** - Autenticação
- **Nginx** - Proxy reverso
- **PostgreSQL** - Banco de dados

## 📁 Estrutura do Projeto

```
IA-MARKDOWN/
├── 📄 Configurações
│   ├── docker/ - Docker Compose
│   ├── scripts/ - Scripts de automação
│   └── .env - Variáveis de ambiente
├── 🎨 Frontend
│   ├── src/ - Código React
│   ├── public/ - Arquivos estáticos
│   └── Dockerfile - Containerização
├── 🔧 Backend
│   ├── src/ - Código Python
│   ├── docs/ - Documentação
│   └── tests/ - Testes
└── 📚 Documentação
    ├── documentation/ - Docs técnicos
    └── README.md - Este arquivo
```

## 🔧 Configuração

### Variáveis de Ambiente

Crie um arquivo `.env` na raiz:

```env
# Aplicação
ENVIRONMENT=production
DEBUG=false

# Banco de dados
DATABASE_URL=postgresql://api_user:api_ia_mti@db:5432/ia_vector_db

# Redis
REDIS_URL=redis://:redis_password@redis:6379/0

# Keycloak
KEYCLOAK_URL=http://keycloak:8080
KEYCLOAK_REALM=ia-markdown
KEYCLOAK_CLIENT_ID=api-client
KEYCLOAK_CLIENT_SECRET=your-secret-key

# Segurança
SECRET_KEY=your-super-secret-key
ACCESS_TOKEN_SECRET_KEY=your-access-token-secret
REFRESH_TOKEN_SECRET_KEY=your-refresh-token-secret

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://frontend:80

# IA
GEMINI_API_KEY=your-gemini-api-key
OPENAI_API_KEY=your-openai-api-key
```

### Keycloak

O sistema configura automaticamente:

1. **Realm**: `ia-markdown`
2. **Client Frontend**: `ia-markdown-frontend`
3. **Client API**: `api-client`
4. **Usuário Admin**: `admin` / `admin123`
5. **Roles**: `user`, `admin`

## 🚀 Deploy

### Docker Compose

```bash
# Produção
docker-compose -f docker/docker-compose.yml up -d

# Desenvolvimento
docker-compose -f docker/docker-compose.dev.yml up -d
```

### Kubernetes (Futuro)

```yaml
# Exemplo de deployment Kubernetes
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ia-markdown-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ia-markdown-api
  template:
    metadata:
      labels:
        app: ia-markdown-api
    spec:
      containers:
      - name: api
        image: ia-markdown-api:latest
        ports:
        - containerPort: 8000
```

## 📊 Monitoramento

### Logs

```bash
# Todos os serviços
docker-compose -f docker/docker-compose.yml logs -f

# Serviço específico
docker-compose -f docker/docker-compose.yml logs -f api
docker-compose -f docker/docker-compose.yml logs -f frontend
```

### Health Checks

- **API**: `GET /health/`
- **Frontend**: `GET /health`
- **Keycloak**: `GET /health/ready`

### Métricas

- **Prometheus** (futuro)
- **Grafana** (futuro)
- **Jaeger** (tracing)

## 🧪 Testes

```bash
# Backend
cd src
pytest tests/

# Frontend
cd frontend
npm test
npm run type-check
```

## 🔒 Segurança

- ✅ **Autenticação** via Keycloak
- ✅ **Autorização** com roles
- ✅ **HTTPS** em produção
- ✅ **Rate limiting**
- ✅ **CORS** configurado
- ✅ **Headers de segurança**
- ✅ **Validação de dados**

## 📈 Performance

- ⚡ **Cache Redis** para sessões
- ⚡ **Vectorstore** otimizado
- ⚡ **CDN** para assets (futuro)
- ⚡ **Load balancing** (futuro)

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudanças (`git commit -am 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request

## 📄 Licença

Este projeto é desenvolvido para o **MTI - GOV** e está sob licença interna.

## 👥 Equipe

- **Matheus Lobo Camara** - Desenvolvedor Backend
- **Equipe MTI** - Suporte e infraestrutura

## 📞 Suporte

- **Email**: matheuscamara@mti.mt.gov.br
- **Documentação**: http://localhost:8000/docs
- **Issues**: GitHub Issues

---

**IA-MARKDOWN** - Transformando documentação em inteligência 🤖

name              | embeddings_count 
--------------------------------+------------------
 collection_diagnostico_iesgo   |              285
 collection_diagnostico_imgg    |              226
 collection_regimento_interno   |               67
 collection_colaborador_unidade |               55
 collection_iesgo               |               41
 collection_pta_descricao       |               22
 collection_iniciativas         |               22
 collection_indicadores         |               21
 collection_riscos              |               20
 collection_oms_unidade         |               14
 collection_imgg                |               14
 collection_estrutura_processos |               12
 collection_padroes             |               11
 collection_estatuto_social     |               10
(14 rows)

Quero que você análise nossos objetivos estratégicos e baseando-se na em outros orgãos públicos / empresas de tecnologia retorne indicadores estratégicos que influenciariam numa melhora significativa na Gestão da MTI: