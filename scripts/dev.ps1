param(
    [Parameter(Position=0)]
    [string]$Command = "help"
)

$Red = "`e[0;31m"
$Green = "`e[0;32m"
$Yellow = "`e[1;33m"
$Blue = "`e[0;34m"
$NC = "`e[0m"

function Invoke-PoetryCommand {
    param([string]$Command)
    & poetry run $Command
}

function Show-Help {
    Write-Host "Comandos disponíveis:" -ForegroundColor Blue
    Write-Host "  help          - Mostrar esta ajuda"
    Write-Host "  install       - Instalar dependências do projeto"
    Write-Host "  install-dev   - Instalar dependências de desenvolvimento"
    Write-Host "  test          - Executar testes"
    Write-Host "  test-cov      - Executar testes com coverage"
    Write-Host "  lint          - Executar linting (black, isort, flake8)"
    Write-Host "  type-check    - Executar type checking"
    Write-Host "  format        - Formatar código (black + isort)"
    Write-Host "  autoflake     - Remover imports não utilizados"
    Write-Host "  dev           - Executar aplicação em modo desenvolvimento"
    Write-Host "  main          - Executar aplicação principal"
    Write-Host "  clean         - Limpar arquivos temporários"
    Write-Host "  docker-build  - Build da imagem Docker (produção)"
    Write-Host "  docker-compose-up - Iniciar todos os serviços"
    Write-Host "  docker-compose-down - Parar todos os serviços"
    Write-Host "  update-deps   - Atualizar dependências"
    Write-Host "  show-deps     - Mostrar dependências"
    Write-Host "  show-outdated - Mostrar dependências desatualizadas"
    Write-Host "  docs-serve    - Servir documentação localmente"
    Write-Host "  docs-build    - Construir documentação"
    Write-Host "  docs-deploy   - Deploy da documentação"
    Write-Host "  all           - Executar todas as verificações"
}

switch ($Command.ToLower()) {
    "help" {
        Show-Help
    }
    "install" {
        Write-Host "Instalando dependências..." -ForegroundColor Blue
        poetry install
        Write-Host "Dependências instaladas com sucesso!" -ForegroundColor Green
    }
    "install-dev" {
        Write-Host "Instalando dependências de desenvolvimento..." -ForegroundColor Blue
        poetry install --with dev,test
        Write-Host "Dependências de desenvolvimento instaladas!" -ForegroundColor Green
    }
    "test" {
        Write-Host "Executando testes..." -ForegroundColor Blue
        Invoke-PoetryCommand "pytest"
        Write-Host "Testes concluídos!" -ForegroundColor Green
    }
    "test-cov" {
        Write-Host "Executando testes com coverage..." -ForegroundColor Blue
        Invoke-PoetryCommand "pytest --cov=src --cov-report=html --cov-report=term-missing"
        Write-Host "Testes com coverage concluídos!" -ForegroundColor Green
    }
    "lint" {
        Write-Host "Executando linting..." -ForegroundColor Blue
        poetry run autoflake --remove-all-unused-imports --remove-unused-variables --in-place --recursive src/ tests/ scripts/
        poetry run black src/ tests/ scripts/
        poetry run isort src/ tests/ scripts/
        poetry run flake8 src/ tests/ scripts/
        Write-Host "Linting concluído!" -ForegroundColor Green
    }
    "type-check" {
        Write-Host "Executando type checking..." -ForegroundColor Blue
        Invoke-PoetryCommand "mypy ."
        Write-Host "Type checking concluído!" -ForegroundColor Green
    }
    "format" {
        Write-Host "Formatando código..." -ForegroundColor Blue
        poetry run autoflake --remove-all-unused-imports --remove-unused-variables --in-place --recursive src/ tests/ scripts/
        poetry run black src/ tests/ scripts/
        poetry run isort src/ tests/ scripts/
        Write-Host "Código formatado!" -ForegroundColor Green
    }
    "autoflake" {
        Write-Host "Removendo imports não utilizados..." -ForegroundColor Blue
        poetry run autoflake --remove-all-unused-imports --remove-unused-variables --in-place --recursive src/ tests/ scripts/
        Write-Host "Imports não utilizados removidos!" -ForegroundColor Green
    }
    "dev" {
        Write-Host "Iniciando aplicação em modo desenvolvimento..." -ForegroundColor Blue
        Invoke-PoetryCommand "uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload"
    }
    "main" {
        Write-Host "Iniciando aplicação principal..." -ForegroundColor Blue
        Invoke-PoetryCommand "uvicorn src.api.main:app --host 0.0.0.0 --port 8000"
    }
    "clean" {
        Write-Host "Limpando arquivos temporários..." -ForegroundColor Blue
        Get-ChildItem -Recurse -Name "*.pyc" | Remove-Item -Force
        Get-ChildItem -Recurse -Directory -Name "__pycache__" | Remove-Item -Recurse -Force
        Get-ChildItem -Recurse -Directory -Name "*.egg-info" | Remove-Item -Recurse -Force
        Get-ChildItem -Recurse -Directory -Name ".pytest_cache" | Remove-Item -Recurse -Force
        Get-ChildItem -Recurse -Directory -Name ".mypy_cache" | Remove-Item -Recurse -Force
        if (Test-Path "htmlcov") { Remove-Item -Recurse -Force "htmlcov" }
        if (Test-Path ".coverage") { Remove-Item -Force ".coverage" }
        Write-Host "Limpeza concluída!" -ForegroundColor Green
    }
    "docker-build" {
        Write-Host "Construindo imagem Docker para produção..." -ForegroundColor Blue
        docker build -f docker/Dockerfile -t ia-markdown:prod .
        Write-Host "Imagem Docker de produção construída!" -ForegroundColor Green
    }
    "docker-compose-up" {
        Write-Host "Iniciando serviços Docker Compose..." -ForegroundColor Blue
        Set-Location docker
        docker-compose up -d
        Set-Location ..
        Write-Host "Serviços iniciados!" -ForegroundColor Green
    }
    "docker-compose-down" {
        Write-Host "Parando serviços Docker Compose..." -ForegroundColor Blue
        Set-Location docker
        docker-compose down
        Set-Location ..
        Write-Host "Serviços parados!" -ForegroundColor Green
    }
    "update-deps" {
        Write-Host "Atualizando dependências..." -ForegroundColor Blue
        poetry update
        Write-Host "Dependências atualizadas!" -ForegroundColor Green
    }
    "show-deps" {
        Write-Host "Dependências do projeto:" -ForegroundColor Blue
        poetry show
    }
    "show-outdated" {
        Write-Host "Dependências desatualizadas:" -ForegroundColor Blue
        poetry show --outdated
    }
    "docs-serve" {
        Write-Host "Servindo documentação localmente..." -ForegroundColor Blue
        poetry run mkdocs serve
    }
    "docs-build" {
        Write-Host "Construindo documentação..." -ForegroundColor Blue
        poetry run mkdocs build
    }
    "docs-deploy" {
        Write-Host "Deployando documentação..." -ForegroundColor Blue
        poetry run mkdocs gh-deploy
    }
    "all" {
        Write-Host "Executando todas as verificações..." -ForegroundColor Blue
        poetry run autoflake --remove-all-unused-imports --remove-unused-variables --in-place --recursive src/ tests/ scripts/
        poetry run black src/ tests/ scripts/
        poetry run isort src/ tests/ scripts/
        poetry run flake8 src/ tests/ scripts/
        poetry run mypy src/ tests/ scripts/
        poetry run pytest
        Write-Host "Todas as verificações concluídas com sucesso!" -ForegroundColor Green
    }
    default {
        Write-Host "Comando '$Command' não reconhecido." -ForegroundColor Red
        Show-Help
    }
} 