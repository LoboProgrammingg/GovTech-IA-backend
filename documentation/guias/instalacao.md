# Guia de Instalação - IA-MARKDOWN

## 🚀 Instalação Completa

Este guia mostra como configurar o ambiente de desenvolvimento do IA-MARKDOWN do zero.

## 📋 Pré-requisitos

### Software Necessário
- **Python 3.10+**: [Download Python](https://python.org)
- **Poetry**: [Instalação Poetry](https://python-poetry.org/docs/#installation)
- **Docker Desktop**: [Download Docker](https://docker.com)
- **Git**: [Download Git](https://git-scm.com)

### Verificação dos Pré-requisitos
```bash
# Verificar Python
python --version  # Deve ser 3.10+

# Verificar Poetry
poetry --version

# Verificar Docker
docker --version
docker-compose --version

# Verificar Git
git --version
```

## 🔧 Instalação Passo a Passo

### 1. Clone do Repositório
```bash
# Clone o repositório
git clone https://gitlab.mti.mt.gov.br/mti/ia-markdown-front
cd ia-markdown
```

### 2. Configuração do Poetry
```bash
# Instalar dependências do projeto
poetry install

# Ativar o ambiente virtual
poetry shell
```

### 3. Configuração das Variáveis de Ambiente
```bash
# Copiar arquivo de exemplo
cp env.example .env

# Editar o arquivo .env com suas configurações
# Use um editor de texto de sua preferência
```

### 4. Configuração das Variáveis de Ambiente

Edite o arquivo `.env` com as seguintes variáveis:

```bash
# Chaves de Segurança
ACCESS_TOKEN_SECRET_KEY=sua_chave_secreta_aqui
REFRESH_TOKEN_SECRET_KEY=sua_chave_refresh_aqui
SECRET_KEY=sua_secret_key_aqui
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_MINUTES=1440

# Banco de Dados
DATABASE_URL=postgresql+asyncpg://api_user:api_ia_mti@localhost:5433/ia_vector_db

# Google Gemini
GEMINI_API_KEY=sua_chave_gemini_aqui

# Keycloak
KEYCLOAK_URL=http://localhost:8080
KEYCLOAK_REALM=master
KEYCLOAK_CLIENT_ID=seu_client_id
KEYCLOAK_CLIENT_SECRET=seu_client_secret
KEYCLOAK_AUDIENCE=seu_audience

# Redis
REDIS_URL=redis://:redis_password@localhost:6379

# Configurações Gerais
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
ENVIRONMENT=development

# Serper API (opcional)
SERPER_API_KEY=sua_chave_serper_aqui
```

### 5. Iniciar Serviços com Docker

```bash
# Navegar para pasta docker
cd docker

# Iniciar serviços de desenvolvimento
docker-compose -f docker-compose.dev.yml up -d

# Verificar se os serviços estão rodando
docker-compose -f docker-compose.dev.yml ps
```

### 6. Configuração do Banco de Dados

```bash
# Aplicar migrações
poetry run alembic upgrade head

# Verificar conexão com banco
poetry run python -c "from src.data.vectorstore.vectorstore_handler import get_connection_string; print('Conexão OK')"
```

### 7. Testar a Instalação

```bash
# Executar testes básicos
.\dev.bat test

# Iniciar servidor de desenvolvimento
.\dev.bat dev
```

## 🐳 Serviços Docker

### Serviços Disponíveis

| Serviço | Porta | Descrição |
|---------|-------|-----------|
| **PostgreSQL** | 5433 | Banco de dados principal |
| **pgAdmin** | 5050 | Interface web para PostgreSQL |
| **Keycloak** | 8080 | Autenticação e autorização |
| **Redis** | 6379 | Cache e rate limiting |

### Acessos

```bash
# PostgreSQL
Host: localhost
Port: 5433
User: api_user
Password: api_ia_mti
Database: ia_vector_db

# pgAdmin
URL: http://localhost:5050
Email: admin@example.com
Password: admin

# Keycloak
URL: http://localhost:8080
Admin: admin
Password: admin
```

## 🔧 Comandos de Desenvolvimento

### Comandos Básicos
```bash
# Formatar código
.\dev.bat format

# Executar testes
.\dev.bat test

# Iniciar servidor
.\dev.bat dev

# Linting
.\dev.bat lint

# Documentação
.\dev.bat docs-serve
```

### Comandos Docker
```bash
# Iniciar serviços
cd docker && docker-compose -f docker-compose.dev.yml up -d

# Parar serviços
cd docker && docker-compose -f docker-compose.dev.yml down

# Ver logs
cd docker && docker-compose -f docker-compose.dev.yml logs -f

# Rebuild
cd docker && docker-compose -f docker-compose.dev.yml up --build
```

## 🧪 Verificação da Instalação

### 1. Teste de Conexão
```bash
# Testar conexão com banco
poetry run python -c "
from src.data.vectorstore.vectorstore_handler import get_connection_string
print('✅ Conexão com banco OK')
"
```

### 2. Teste da API
```bash
# Iniciar servidor
.\dev.bat dev

# Em outro terminal, testar health check
curl http://localhost:8000/health
```

### 3. Teste do Vectorstore
```bash
# Testar carregamento do vectorstore
poetry run python -c "
from src.data.vectorstore.vectorstore_handler import list_available_vectorstores
print('Vectorstores disponíveis:', list_available_vectorstores())
"
```

## 🔍 Troubleshooting

### Problema: Poetry não encontrado
```bash
# Instalar Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Adicionar ao PATH (Windows)
# Adicione %APPDATA%\Python\Scripts ao PATH
```

### Problema: Docker não inicia
```bash
# Verificar se Docker Desktop está rodando
docker ps

# Reiniciar Docker Desktop se necessário
```

### Problema: Banco não conecta
```bash
# Verificar se PostgreSQL está rodando
docker ps | grep postgres

# Verificar logs
cd docker && docker-compose -f docker-compose.dev.yml logs db
```

### Problema: Variáveis de ambiente
```bash
# Verificar se .env existe
ls -la .env

# Verificar variáveis carregadas
poetry run python -c "import os; print('DATABASE_URL:', os.getenv('DATABASE_URL'))"
```

## ✅ Checklist de Instalação

- [ ] Python 3.10+ instalado
- [ ] Poetry instalado
- [ ] Docker Desktop instalado
- [ ] Repositório clonado
- [ ] Dependências instaladas (`poetry install`)
- [ ] Arquivo `.env` configurado
- [ ] Serviços Docker rodando
- [ ] Migrações aplicadas
- [ ] Testes passando
- [ ] API respondendo em `http://localhost:8000`

## 🎯 Próximos Passos

Após a instalação bem-sucedida:

1. **Configure o Keycloak** para autenticação
2. **Adicione documentos** para processamento
3. **Configure os retrievers** conforme necessário
4. **Teste a API** com diferentes cenários
5. **Explore a documentação** para mais detalhes

---

**🎉 Instalação concluída!** O IA-MARKDOWN está pronto para desenvolvimento. 