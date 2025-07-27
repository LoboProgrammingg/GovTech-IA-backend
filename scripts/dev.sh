#!/bin/bash

# Script de desenvolvimento para IA-MARKDOWN com Poetry
# Atualizado para a nova estrutura src/

set -e

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Função para imprimir mensagens coloridas
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Verificar se Poetry está instalado
check_poetry() {
    if ! command -v poetry &> /dev/null; then
        print_error "Poetry não está instalado. Instalando..."
        curl -sSL https://install.python-poetry.org | python3 -
        export PATH="$HOME/.local/bin:$PATH"
        print_success "Poetry instalado com sucesso!"
    else
        print_success "Poetry já está instalado!"
    fi
}

# Instalar dependências
install_deps() {
    print_status "Instalando dependências..."
    poetry install
    print_success "Dependências instaladas!"
}

# Instalar dependências de desenvolvimento
install_dev_deps() {
    print_status "Instalando dependências de desenvolvimento..."
    poetry install --with dev,test
    print_success "Dependências de desenvolvimento instaladas!"
}

# Executar testes
run_tests() {
    print_status "Executando testes..."
    poetry run pytest
    print_success "Testes concluídos!"
}

# Executar linting
run_lint() {
    print_status "Executando linting..."
    poetry run black .
    poetry run isort .
    poetry run flake8 .
    print_success "Linting concluído!"
}

# Executar type checking
run_type_check() {
    print_status "Executando type checking..."
    poetry run mypy .
    print_success "Type checking concluído!"
}

# Executar aplicação em modo desenvolvimento
run_dev() {
    print_status "Iniciando aplicação em modo desenvolvimento..."
    poetry run uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
}

# Executar aplicação principal
run_main() {
    print_status "Iniciando aplicação principal..."
    poetry run python src/api/main.py
}

# Executar aplicação da API principal
run_api() {
    print_status "Iniciando aplicação da API principal..."
    poetry run uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
}

# Analisar arquivos da API
analyze_api() {
    print_status "Analisando arquivos da API..."
    poetry run python scripts/consolidate_api.py
}

# Verificar estrutura do projeto
check_structure() {
    print_status "Verificando estrutura do projeto..."
    
    # Verificar se a estrutura src/ existe
    if [ ! -d "src" ]; then
        print_error "Estrutura src/ não encontrada!"
        return 1
    fi
    
    # Verificar se os diretórios principais existem
    required_dirs=("src/api" "src/core" "src/ai" "src/data" "tests" "scripts" "docs" "docker" "configs")
    
    for dir in "${required_dirs[@]}"; do
        if [ -d "$dir" ]; then
            print_success "✅ $dir"
        else
            print_warning "⚠️  $dir (não encontrado)"
        fi
    done
    
    print_success "Verificação de estrutura concluída!"
}

# Limpar arquivos temporários
clean() {
    print_status "Limpando arquivos temporários..."
    find . -type f -name "*.pyc" -delete
    find . -type d -name "__pycache__" -delete
    find . -type d -name "*.egg-info" -exec rm -rf {} +
    find . -type d -name ".pytest_cache" -exec rm -rf {} +
    find . -type d -name ".mypy_cache" -exec rm -rf {} +
    rm -rf htmlcov/
    rm -f .coverage
    print_success "Limpeza concluída!"
}

# Mostrar ajuda
show_help() {
    echo "Script de desenvolvimento para IA-MARKDOWN (Nova Estrutura)"
    echo ""
    echo "Uso: $0 [comando]"
    echo ""
    echo "Comandos disponíveis:"
    echo "  install      - Instalar dependências"
    echo "  install-dev  - Instalar dependências de desenvolvimento"
    echo "  test         - Executar testes"
    echo "  lint         - Executar linting (black, isort, flake8)"
    echo "  type-check   - Executar type checking (mypy)"
    echo "  dev          - Executar aplicação em modo desenvolvimento"
    echo "  main         - Executar aplicação principal"
    echo "  api          - Executar aplicação da API principal"
    echo "  analyze-api  - Analisar arquivos da API"
    echo "  check        - Verificar se Poetry está instalado"
    echo "  structure    - Verificar estrutura do projeto"
    echo "  clean        - Limpar arquivos temporários"
    echo "  help         - Mostrar esta ajuda"
    echo ""
    echo "Exemplos:"
    echo "  $0 install"
    echo "  $0 dev"
    echo "  $0 test"
    echo "  $0 structure"
}

# Main script
case "${1:-help}" in
    "install")
        check_poetry
        install_deps
        ;;
    "install-dev")
        check_poetry
        install_dev_deps
        ;;
    "test")
        run_tests
        ;;
    "lint")
        run_lint
        ;;
    "type-check")
        run_type_check
        ;;
    "dev")
        run_dev
        ;;
    "main")
        run_main
        ;;
    "api")
        run_api
        ;;
    "analyze-api")
        analyze_api
        ;;
    "check")
        check_poetry
        ;;
    "structure")
        check_structure
        ;;
    "clean")
        clean
        ;;
    "help"|*)
        show_help
        ;;
esac 