# IA-MARKDOWN - Sistema de IA para Documentação MTI

## Visão Geral

O IA-MARKDOWN é um sistema inteligente de processamento e consulta de documentação desenvolvido para a Secretaria de Estado de Tecnologia da Informação (MTI) do Governo do Estado de Mato Grosso. O sistema utiliza tecnologias de Inteligência Artificial para fornecer respostas precisas baseadas na documentação oficial da MTI.

## 🚀 Funcionalidades Principais

- **Autenticação Unificada**: Integração com MT Login (sistema de autenticação do Governo de MT)
- **Processamento de Documentos**: Análise inteligente de documentação em Markdown
- **Chat Inteligente**: Interface conversacional para consultas sobre documentação
- **Busca Semântica**: Localização de informações usando IA
- **Geração de Templates**: Criação automática de documentos baseados em padrões
- **API RESTful**: Interface programática para integração com outros sistemas

## 🔐 Autenticação MT Login

O sistema está integrado com o **MT Login**, a plataforma de autenticação unificada do Governo do Estado de Mato Grosso. Esta integração permite:

- **Login Único**: Uma única credencial para acessar múltiplos serviços
- **Dados Pessoais**: Acesso a informações como CPF, nome, email
- **Controle de Acesso**: Gerenciamento de permissões baseado em roles
- **Segurança**: Autenticação via OAuth2.0/OpenID Connect

### Ambientes Disponíveis

| Ambiente | URL | Status |
|----------|-----|--------|
| **DEV** | `https://dev.login.mt.gov.br` | Desenvolvimento |
| **HOMOL** | `https://hml.login.mt.gov.br` | ✅ Homologação (Atual) |
| **PROD** | `https://login.mt.gov.br` | Produção |

## 🛠️ Tecnologias Utilizadas

### Backend
- **FastAPI**: Framework web moderno e rápido
- **Python 3.11+**: Linguagem principal
- **PostgreSQL + pgvector**: Banco de dados com suporte a vetores
- **Keycloak**: Integração com MT Login
- **LangChain**: Framework para aplicações de IA
- **Gemini AI**: Modelo de linguagem do Google

### Frontend
- **React 18**: Biblioteca JavaScript para interfaces
- **TypeScript**: Tipagem estática
- **Vite**: Build tool moderno
- **Tailwind CSS**: Framework CSS utilitário
- **Keycloak JS**: Cliente JavaScript para autenticação

### DevOps
- **Docker**: Containerização
- **Docker Compose**: Orquestração de containers
- **Poetry**: Gerenciamento de dependências Python
- **Alembic**: Migrações de banco de dados

## 📋 Pré-requisitos

- **Docker** e **Docker Compose**
- **Node.js** 18+ (para desenvolvimento frontend)
- **Python** 3.11+ (para desenvolvimento backend)
- **Poetry** (gerenciador de dependências Python)

## 🚀 Instalação e Configuração

### 1. Clone o Repositório

```bash
git clone <repository-url>
cd IA-MARKDOWN
```

### 2. Configuração do Ambiente

#### Para Ambiente de Homologação (Recomendado)

```bash
# Copiar arquivo de configuração
cp env.homologation.example .env

# Editar configurações (opcional - já configurado para testes)
nano .env
```

#### Configurações Importantes

```bash
# Configurações MT Login - Homologação
KEYCLOAK_URL=https://hml.login.mt.gov.br/auth
KEYCLOAK_REALM=mt-realm
KEYCLOAK_CLIENT_ID=projeto-template-integracao
KEYCLOAK_CLIENT_SECRET=projeto-secret
KEYCLOAK_AUDIENCE=projeto-template-integracao

# Frontend
VITE_KEYCLOAK_URL=https://hml.login.mt.gov.br/auth
VITE_KEYCLOAK_REALM=mt-realm
VITE_KEYCLOAK_CLIENT_ID=projeto-template-integracao
```

### 3. Validação da Configuração

#### Windows (PowerShell - Recomendado)

```powershell
# Executar script de validação PowerShell
.\scripts\validate-mt-login.ps1
```

#### Windows (Python Direto)

```bash
# Instalar dependências
poetry install

# Executar validação
python scripts/validate-mt-login-simple.py
```

#### Linux/Mac

```bash
# Instalar dependências
poetry install

# Executar validação
python scripts/validate-mt-login.py
```

### 4. Inicialização com Docker

```bash
# Criar rede Docker
docker network create docker_ia-network-dev

# Iniciar serviços backend
cd docker/backend
docker-compose up -d

# Iniciar serviços frontend
cd ../frontend
docker-compose up -d
```

## 🔧 Desenvolvimento

### Backend

```bash
# Instalar dependências
poetry install

# Executar em modo desenvolvimento
poetry run uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

```bash
cd frontend

# Instalar dependências
npm install

# Executar em modo desenvolvimento
npm run dev
```

## 📚 Documentação

### Integração MT Login

- [Guia de Integração](documentation/guias/integracao-mt-login.md)
- [Configuração de Ambientes](documentation/arquitetura/estrutura.md)
- [Troubleshooting](documentation/referencia/troubleshooting.md)

### API

- [Documentação da API](http://localhost:8000/docs)
- [Endpoints](documentation/api/endpoints.md)
- [Schemas](documentation/api/documentacao.md)

### Arquitetura

- [Visão Geral](documentation/arquitetura/visao-geral.md)
- [Componentes](documentation/arquitetura/componentes.md)
- [Fluxo de Dados](documentation/arquitetura/estrutura.md)

## 🔍 Testes

### Validação da Configuração

```bash
# Windows (PowerShell)
.\scripts\validate-mt-login.ps1

# Windows (Python)
python scripts/validate-mt-login-simple.py

# Linux/Mac
python scripts/validate-mt-login.py

# Testar conectividade
curl http://localhost:8000/health/
```

### Testes de Autenticação

```bash
# Testar login programático
python scripts/test-mti-keycloak.py

# Testar fluxo completo
python scripts/test-complete-login.py
```

## 🚨 Troubleshooting

### Problemas Comuns

#### 1. Erro de CORS

**Sintoma**: `CORS policy: No 'Access-Control-Allow-Origin' header`

**Solução**:
```bash
# Verificar configuração CORS no .env
CORS_ALLOWED_ORIGINS=http://localhost:3000,https://documentacao-mti.app.cloud.mti.mt.gov.br
```

#### 2. Token Inválido

**Sintoma**: `Token JWT do MT Login inválido`

**Solução**:
```bash
# Executar validação
python scripts/validate-mt-login-simple.py

# Verificar configurações do Keycloak
KEYCLOAK_URL=https://hml.login.mt.gov.br/auth
KEYCLOAK_REALM=mt-realm
KEYCLOAK_CLIENT_ID=projeto-template-integracao
```

#### 3. Client ID Não Encontrado

**Sintoma**: `Client not found`

**Solução**:
- Aguardar criação do client específico pela SEPLAG
- Usar client de exemplo para testes: `projeto-template-integracao`

#### 4. Erro de Import no Windows

**Sintoma**: `ModuleNotFoundError: No module named 'src'`

**Solução**:
```powershell
# Usar o script PowerShell
.\scripts\validate-mt-login.ps1

# Ou usar o script simples
python scripts/validate-mt-login-simple.py
```

## 📞 Suporte

### MT Login
- **Email**: suporte.mtlogin@mti.mt.gov.br
- **Documentação**: https://documentacao-mti.app.cloud.mti.mt.gov.br

### Desenvolvimento
- **Issues**: GitHub Issues
- **Documentação**: `/documentation/`
- **Logs**: `/logs/`

## 🔄 Próximos Passos

### 1. Solicitação de Client ID Específico

Para obter um client_id específico para a aplicação:

1. **Contatar SEPLAG**: Solicitar criação do client
2. **Fornecer Informações**:
   - Nome da aplicação: `IA-MARKDOWN`
   - URLs de redirecionamento
   - Escopo necessário
3. **Aguardar Aprovação**: Processo pode levar alguns dias

### 2. Migração para Produção

Quando o client_id de produção for criado:

1. **Atualizar Configurações**:
   - Alterar URLs para produção
   - Configurar client_id específico
   - Ajustar CORS origins
2. **Testes de Integração**:
   - Validar fluxo completo
   - Testar com usuários reais
   - Verificar logs de auditoria

## 📄 Licença

Este projeto é desenvolvido para a Secretaria de Estado de Tecnologia da Informação (MTI) do Governo do Estado de Mato Grosso.

## 🤝 Contribuição

Para contribuir com o projeto:

1. Fork o repositório
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

---

**Desenvolvido para a MTI - Secretaria de Estado de Tecnologia da Informação** 