# 🚀 IA-MARKDOWN - Sistema de IA com RAG

Bem-vindo à documentação completa do **IA-MARKDOWN**, um sistema avançado de Inteligência Artificial com Retrieval-Augmented Generation (RAG) desenvolvido para processar e analisar documentos markdown.

## 🎯 Visão Geral

O IA-MARKDOWN é uma API robusta que combina:

- **FastAPI** para API REST de alta performance
- **LangChain** para orquestração de LLMs
- **Google Gemini** para embeddings e processamento de linguagem
- **PostgreSQL** com pgvector para armazenamento vetorial
- **Keycloak** para autenticação enterprise
- **Docker** para containerização completa

## 🏗️ Arquitetura

```mermaid
graph TB
    A[Cliente] --> B[FastAPI]
    B --> C[Autenticação Keycloak]
    B --> D[Pipeline de IA]
    D --> E[LangChain]
    E --> F[LLM Gemini]
    D --> G[Retrievers]
    G --> H[PGVector PostgreSQL]
    H --> I[PostgreSQL + pgvector]
    B --> J[Redis Cache]
```

## 🚀 Começando Rápido

### Pré-requisitos

- Python 3.10+
- Poetry
- Docker e Docker Compose
- PostgreSQL com pgvector

### Instalação

```bash
# Clone o repositório
git clone https://github.com/matheuscamara/ia-markdown.git
cd ia-markdown

# Instale as dependências
poetry install

# Configure as variáveis de ambiente
cp env.example .env
# Edite o arquivo .env com suas configurações

# Execute a aplicação
poetry run uvicorn src.api.main:app --reload
```

### Usando Docker

```bash
# Inicie os serviços de desenvolvimento
cd docker
docker-compose -f docker-compose.dev.yml up -d

# Acesse a API
curl http://localhost:8000/health
```

## 📚 Documentação

### 🧭 Navegação Rápida

- **[Guias](guias/instalacao/)** - Tutoriais e guias práticos
- **[Arquitetura](arquitetura/estrutura/)** - Visão geral da arquitetura
- **[API](api/documentacao/)** - Documentação completa da API
- **[IA e RAG](docs-tecnicas/busca-web/)** - Sistema de Inteligência Artificial
- **[Dados](docs-tecnicas/controle-sites/)** - Sistema de dados e vectorstore
- **[Testes](referencia/troubleshooting/)** - Estratégia e execução de testes
- **[Referência](referencia/comandos/)** - Comandos e configurações

### 🔍 Busca

Use a barra de pesquisa no canto superior direito para encontrar rapidamente qualquer informação na documentação.

## 🛠️ Desenvolvimento

### Comandos Úteis

```bash
# Formatar código
.\dev.bat format

# Executar testes
.\dev.bat test

# Iniciar servidor de desenvolvimento
.\dev.bat dev

# Executar linting
.\dev.bat lint

# Servir documentação
.\dev.bat docs-serve
```

### Estrutura do Projeto

```
IA-MARKDOWN/
├── src/
│   ├── ai/          # Sistema de IA
│   ├── api/         # API FastAPI
│   ├── core/        # Configurações centrais
│   └── data/        # Sistema de dados
├── tests/           # Testes automatizados
├── docs/            # Documentação para embeddings
├── documentation/   # Documentação MkDocs
├── docker/          # Configurações Docker
└── database/        # Dados vetoriais
```

## 🎯 Características Principais

### ✅ Sistema de IA Avançado
- **Pipeline modular** de processamento
- **Múltiplos retrievers** especializados
- **Sistema de memória** inteligente
- **Ferramentas de IA** integradas

### ✅ API Enterprise-Grade
- **Autenticação robusta** com Keycloak
- **Rate limiting** configurável
- **Validação de dados** com Pydantic
- **Documentação automática** com OpenAPI

### ✅ Sistema de Dados Escalável
- **Vectorstore PostgreSQL** com pgvector
- **Processadores especializados** para diferentes tipos de documento
- **Sistema de ingestão** automatizado
- **Cache Redis** para performance

### ✅ Configuração Flexível
- **Ambiente de desenvolvimento** com Docker Compose
- **Configurações separadas** por ambiente
- **Variáveis de ambiente** organizadas
- **Scripts de automação** para Windows

## 🤝 Contribuindo

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está licenciado sob a licença MIT - veja o arquivo [LICENSE](https://github.com/matheuscamara/ia-markdown/blob/main/LICENSE) para detalhes.

## 📞 Suporte

- **Issues**: [GitHub Issues](https://github.com/matheuscamara/ia-markdown/issues)
- **Documentação**: Esta documentação
- **Email**: matheuscamara@mti.mt.gov.br

---

<div align="center">

**IA-MARKDOWN** - Transformando documentos em conhecimento inteligente

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com)
[![LangChain](https://img.shields.io/badge/LangChain-0.0.350+-orange.svg)](https://langchain.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/matheuscamara/ia-markdown/blob/main/LICENSE)

</div> 