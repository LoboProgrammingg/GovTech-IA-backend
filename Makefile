.PHONY: help install install-dev test lint type-check dev main clean docker-build docker-run validate-mt-login validate-mt-login-simple validate-mt-login-basic validate-production backup-production

# Variáveis
PYTHON := poetry run python
PIP := poetry run pip
PYTEST := poetry run pytest
BLACK := poetry run black
ISORT := poetry run isort
FLAKE8 := poetry run flake8
MYPY := poetry run mypy
UVICORN := poetry run uvicorn

# Cores para output
RED := \033[0;31m
GREEN := \033[0;32m
YELLOW := \033[1;33m
BLUE := \033[0;34m
NC := \033[0m # No Color

help: ## Mostrar esta ajuda
	@echo "Comandos disponíveis:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(BLUE)%-20s$(NC) %s\n", $$1, $$2}'

install: ## Instalar dependências do projeto
	@echo "$(BLUE)Instalando dependências...$(NC)"
	poetry install
	@echo "$(GREEN)Dependências instaladas com sucesso!$(NC)"

install-dev: ## Instalar dependências de desenvolvimento
	@echo "$(BLUE)Instalando dependências de desenvolvimento...$(NC)"
	poetry install --with dev,test
	@echo "$(GREEN)Dependências de desenvolvimento instaladas!$(NC)"

test: ## Executar testes
	@echo "$(BLUE)Executando testes...$(NC)"
	$(PYTEST)
	@echo "$(GREEN)Testes concluídos!$(NC)"

test-cov: ## Executar testes com coverage
	@echo "$(BLUE)Executando testes com coverage...$(NC)"
	$(PYTEST) --cov=src --cov-report=html --cov-report=term-missing
	@echo "$(GREEN)Testes com coverage concluídos!$(NC)"

lint: ## Executar linting (black, isort, flake8)
	@echo "$(BLUE)Executando linting...$(NC)"
	$(BLACK) .
	$(ISORT) .
	$(FLAKE8) .
	@echo "$(GREEN)Linting concluído!$(NC)"

type-check: ## Executar type checking
	@echo "$(BLUE)Executando type checking...$(NC)"
	$(MYPY) .
	@echo "$(GREEN)Type checking concluído!$(NC)"

format: ## Formatar código (black + isort)
	@echo "$(BLUE)Formatando código...$(NC)"
	$(BLACK) .
	$(ISORT) .
	@echo "$(GREEN)Código formatado!$(NC)"

dev: ## Executar aplicação em modo desenvolvimento
	@echo "$(BLUE)Iniciando aplicação em modo desenvolvimento...$(NC)"
	$(UVICORN) src.api.main:app --host 0.0.0.0 --port 8000 --reload

main: ## Executar aplicação principal
	@echo "$(BLUE)Iniciando aplicação principal...$(NC)"
	$(UVICORN) src.api.main:app --host 0.0.0.0 --port 8000

validate-mt-login: ## Validar configuração do MT Login (Linux/Mac)
	@echo "$(BLUE)Validando configuração do MT Login...$(NC)"
	$(PYTHON) scripts/validate-mt-login.py

validate-mt-login-simple: ## Validar configuração do MT Login (Windows)
	@echo "$(BLUE)Validando configuração do MT Login (versão simples)...$(NC)"
	$(PYTHON) scripts/validate-mt-login-simple.py

validate-mt-login-basic: ## Validar configuração do MT Login (versão básica - independente)
	@echo "$(BLUE)Validando configuração do MT Login (versão básica)...$(NC)"
	python scripts/validate-mt-login-basic.py

validate-production: ## Validar configurações de produção
	@echo "$(BLUE)Validando configurações de produção...$(NC)"
	python scripts/validate-production.py

backup-production: ## Fazer backup antes da migração para produção
	@echo "$(BLUE)Fazendo backup antes da migração para produção...$(NC)"
	python scripts/backup-production.py

validate-mt-login-ps: ## Validar configuração do MT Login (PowerShell)
	@echo "$(BLUE)Validando configuração do MT Login via PowerShell...$(NC)"
	@if [ "$(OS)" = "Windows_NT" ]; then \
		powershell -ExecutionPolicy Bypass -File scripts/validate-mt-login.ps1; \
	else \
		echo "$(YELLOW)Este comando é específico para Windows$(NC)"; \
		echo "$(YELLOW)Use 'make validate-mt-login' para Linux/Mac$(NC)"; \
	fi

setup-env: ## Configurar arquivo .env para homologação
	@echo "$(BLUE)Configurando arquivo .env para homologação...$(NC)"
	@if [ ! -f .env ]; then \
		cp env.homologation.example .env; \
		echo "$(GREEN)Arquivo .env criado a partir do exemplo de homologação$(NC)"; \
	else \
		echo "$(YELLOW)Arquivo .env já existe$(NC)"; \
	fi

setup-production: ## Configurar arquivo .env para produção
	@echo "$(BLUE)Configurando arquivo .env para produção...$(NC)"
	@if [ ! -f .env ]; then \
		cp env.production.example .env; \
		echo "$(GREEN)Arquivo .env criado a partir do exemplo de produção$(NC)"; \
		echo "$(YELLOW)⚠️ Configure as variáveis de produção no arquivo .env$(NC)"; \
	else \
		echo "$(YELLOW)Arquivo .env já existe - faça backup primeiro$(NC)"; \
		echo "$(YELLOW)Execute: make backup-production$(NC)"; \
	fi

clean: ## Limpar arquivos temporários
	@echo "$(BLUE)Limpando arquivos temporários...$(NC)"
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	rm -rf htmlcov/
	rm -f .coverage
	@echo "$(GREEN)Limpeza concluída!$(NC)"

docker-build: ## Build da imagem Docker (produção)
	@echo "$(BLUE)Construindo imagem Docker para produção...$(NC)"
	docker build -f docker/Dockerfile -t ia-markdown:prod .
	@echo "$(GREEN)Imagem Docker de produção construída!$(NC)"

docker-build-dev: ## Build da imagem Docker (desenvolvimento)
	@echo "$(BLUE)Construindo imagem Docker para desenvolvimento...$(NC)"
	docker build -f docker/Dockerfile --target dev -t ia-markdown:dev .
	@echo "$(GREEN)Imagem Docker de desenvolvimento construída!$(NC)"

docker-compose-up: ## Iniciar todos os serviços (produção)
	@echo "$(BLUE)Iniciando serviços Docker Compose...$(NC)"
	cd docker && docker-compose up -d
	@echo "$(GREEN)Serviços iniciados!$(NC)"

docker-compose-down: ## Parar todos os serviços
	@echo "$(BLUE)Parando serviços Docker Compose...$(NC)"
	cd docker && docker-compose down
	@echo "$(GREEN)Serviços parados!$(NC)"

docker-compose-dev: ## Iniciar serviços de desenvolvimento
	@echo "$(BLUE)Iniciando serviços de desenvolvimento...$(NC)"
	cd docker && docker-compose -f docker-compose.dev.yml up -d
	@echo "$(GREEN)Serviços de desenvolvimento iniciados!$(NC)"

docker-compose-test: ## Executar testes em containers
	@echo "$(BLUE)Executando testes em containers...$(NC)"
	cd docker && docker-compose -f docker-compose.test.yml up --abort-on-container-exit
	@echo "$(GREEN)Testes concluídos!$(NC)"

docker-logs: ## Ver logs dos containers
	@echo "$(BLUE)Mostrando logs dos containers...$(NC)"
	cd docker && docker-compose logs -f

docker-clean: ## Limpar containers e imagens
	@echo "$(BLUE)Limpando containers e imagens...$(NC)"
	docker system prune -f
	docker volume prune -f
	@echo "$(GREEN)Limpeza concluída!$(NC)"

update-deps: ## Atualizar dependências
	@echo "$(BLUE)Atualizando dependências...$(NC)"
	poetry update
	@echo "$(GREEN)Dependências atualizadas!$(NC)"

show-deps: ## Mostrar dependências
	@echo "$(BLUE)Dependências do projeto:$(NC)"
	poetry show

show-outdated: ## Mostrar dependências desatualizadas
	@echo "$(BLUE)Dependências desatualizadas:$(NC)"
	poetry show --outdated

pre-commit-install: ## Instalar pre-commit hooks
	@echo "$(BLUE)Instalando pre-commit hooks...$(NC)"
	poetry run pre-commit install
	@echo "$(GREEN)Pre-commit hooks instalados!$(NC)"

pre-commit-run: ## Executar pre-commit hooks
	@echo "$(BLUE)Executando pre-commit hooks...$(NC)"
	poetry run pre-commit run --all-files
	@echo "$(GREEN)Pre-commit hooks executados!$(NC)"

check-poetry: ## Verificar se Poetry está instalado
	@echo "$(BLUE)Verificando instalação do Poetry...$(NC)"
	@if command -v poetry >/dev/null 2>&1; then \
		echo "$(GREEN)Poetry está instalado!$(NC)"; \
	else \
		echo "$(RED)Poetry não está instalado. Instalando...$(NC)"; \
		curl -sSL https://install.python-poetry.org | python3 -; \
		echo "$(GREEN)Poetry instalado com sucesso!$(NC)"; \
	fi

setup: check-poetry install-dev pre-commit-install ## Configuração completa do projeto
	@echo "$(GREEN)Configuração completa concluída!$(NC)"

all: format lint type-check test ## Executar todas as verificações
	@echo "$(GREEN)Todas as verificações concluídas com sucesso!$(NC)"

consolidate-api: ## Analisar e consolidar arquivos da API
	@echo "$(BLUE)Analisando arquivos da API...$(NC)"
	poetry run python scripts/consolidate_api.py
	@echo "$(GREEN)Análise concluída!$(NC)"

consolidate-api-auto: ## Consolidar arquivos da API automaticamente
	@echo "$(BLUE)Consolidando arquivos da API automaticamente...$(NC)"
	poetry run python scripts/consolidate_api_files.py
	@echo "$(GREEN)Consolidação automática concluída!$(NC)"

backup-main-api: ## Fazer backup do main_api.py antes da consolidação
	@echo "$(BLUE)Fazendo backup do main_api.py...$(NC)"
	cp main_api.py main_api.py.backup
	@echo "$(GREEN)Backup criado: main_api.py.backup$(NC)"

remove-main-api: ## Remover main_api.py após consolidação
	@echo "$(YELLOW)Removendo main_api.py...$(NC)"
	rm -f main_api.py
	@echo "$(GREEN)main_api.py removido!$(NC)"