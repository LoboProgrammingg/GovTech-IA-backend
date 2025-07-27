# IA-MARKDOWN

API do Chatbot com RAG - Sistema de IA que utiliza múltiplos Vectorstores

---

## Índice
- [Visão Geral](#visão-geral)
- [Pré-requisitos](#pré-requisitos)
- [Configuração de Ambiente](#configuração-de-ambiente)
- [Instalação de Dependências](#instalação-de-dependências)
- [Como Subir o Projeto](#como-subir-o-projeto)
- [Comandos Principais](#comandos-principais)
- [Acesso aos Serviços](#acesso-aos-serviços)
- [Fluxo de Autenticação](#fluxo-de-autenticação)
- [Dicas para Desenvolvimento](#dicas-para-desenvolvimento)

---

## Visão Geral

Este projeto é uma API para gerenciamento de recursos de IA (documentos, prompts, contextos, pipelines, retrievers, etc), utilizando FastAPI, PostgreSQL (com pgvector), Redis e Keycloak para autenticação.

---

## Pré-requisitos

- Python 3.10+
- [Poetry](https://python-poetry.org/)
- Docker e Docker Compose
- (Opcional) Make

---

## Configuração de Ambiente

1. **Variáveis de Ambiente**
   - Copie `env.example` para `.env` na raiz do projeto e ajuste os valores.
   - Para Docker, copie `docker/env.example` para `docker/.env` e ajuste.

Principais variáveis:
- Chaves secretas (`SECRET_KEY`, `ACCESS_TOKEN_SECRET_KEY`, etc)
- Conexão com banco (`DATABASE_URL`)
- Chaves de provedores de IA (Gemini, OpenAI, VertexAI)
- Configurações do Keycloak
- URL do Redis

---

## Instalação de Dependências

### Local (sem Docker)
```bash
make setup
```
Esse comando:
- Garante que o Poetry está instalado
- Instala todas as dependências (inclusive de dev e test)
- Instala hooks do pre-commit

### Com Docker
- Os containers já instalam as dependências automaticamente ao subir.

---

## Como Subir o Projeto

### Modo Local (Desenvolvimento)

1. **Suba os serviços de apoio (DB, Redis, Keycloak, PGAdmin):**
   ```bash
   make docker-compose-dev
   ```

2. **Rode a API (FastAPI):**
   ```bash
   make dev
   # ou diretamente
   poetry run uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
   ```

### Modo Docker (Tudo em container)

1. **Subir todos os serviços:**
   ```bash
   make docker-compose-up
   # ou, para desenvolvimento
   make docker-compose-dev
   ```

2. **Parar todos os serviços:**
   ```bash
   make docker-compose-down
   ```

---

## Comandos Principais

- **Testes:**
  - `make test`
  - `make test-cov` (com coverage)
- **Lint e formatação:**
  - `make lint`
  - `make format`
- **Type checking:**
  - `make type-check`
- **Atualizar dependências:**
  - `make update-deps`
- **Ver logs dos containers:**
  - `make docker-logs`
- **Limpar containers/imagens:**
  - `make docker-clean`
- **Instalar hooks do pre-commit:**
  - `make pre-commit-install`

---

## Acesso aos Serviços

- **API:** http://localhost:8000
- **PGAdmin:** http://localhost:5050 (usuário/senha: admin/admin)
- **Keycloak:** http://localhost:8080 (usuário/senha: admin/admin)
- **Banco de dados:** localhost:5433 (usuário: api_user, senha: api_ia_mti, banco: ia_vector_db)
- **Redis:** localhost:6379 (senha: redis_password)

---

## Fluxo de Autenticação

A API utiliza JWT emitido pelo Keycloak.

Para obter um token, faça POST para:
```
http://localhost:8080/realms/ia-markdown/protocol/openid-connect/token
```
com as credenciais do usuário.

---

## Dicas para Desenvolvimento

- Sempre confira e ajuste as variáveis de ambiente antes de subir.
- Use o Makefile para facilitar comandos comuns.
- Para desenvolvimento, use o Docker apenas para os serviços de apoio (DB, Redis, Keycloak) e rode a API localmente para hot-reload mais rápido.
- Para produção, utilize o build Docker de produção (`make docker-build`).

---

Se precisar de exemplos de uso de endpoints, testes ou integração, consulte a pasta `src/api/tests` ou peça mais detalhes!