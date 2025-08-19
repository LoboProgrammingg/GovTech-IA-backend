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
    Write-Host "🚀 IA-MARKDOWN - Comandos de Desenvolvimento" -ForegroundColor Cyan
    Write-Host "================================================" -ForegroundColor Cyan
    Write-Host ""
    
    Write-Host "📦 INSTALACAO E DEPENDENCIAS:" -ForegroundColor Yellow
    Write-Host '  install       - Instalar dependencias do projeto (Poetry)'
    Write-Host "  install-dev   - Instalar dependencias de desenvolvimento"
    Write-Host '  install-frontend - Instalar dependencias do frontend (npm)'
    Write-Host "  update-deps   - Atualizar dependencias"
    Write-Host "  show-deps     - Mostrar dependencias"
    Write-Host "  show-outdated - Mostrar dependencias desatualizadas"
    Write-Host ""
    
    Write-Host "🐳 DOCKER E CONTAINERS:" -ForegroundColor Yellow
    Write-Host '  docker-backend-up    - Iniciar backend (PostgreSQL + Keycloak + API)'
    Write-Host "  docker-backend-down  - Parar backend"
    Write-Host "  docker-frontend-up   - Iniciar frontend"
    Write-Host "  docker-frontend-down - Parar frontend"
    Write-Host "  docker-all-up        - Iniciar todos os servicos"
    Write-Host "  docker-all-down      - Parar todos os servicos"
    Write-Host '  docker-build         - Build da imagem Docker (producao)'
    Write-Host ""
    
    Write-Host "🔧 DESENVOLVIMENTO:" -ForegroundColor Yellow
    Write-Host "  dev           - Executar API em modo desenvolvimento"
    Write-Host "  dev-frontend  - Executar frontend em modo desenvolvimento"
    Write-Host '  main          - Executar aplicacao principal (producao)'
    Write-Host ""
    
    Write-Host "🧪 TESTES E QUALIDADE:" -ForegroundColor Yellow
    Write-Host "  test          - Executar testes"
    Write-Host "  test-cov      - Executar testes com coverage"
    Write-Host "  lint          - Executar linting (black, isort, flake8)"
    Write-Host "  lint-frontend - Executar linting do frontend"
    Write-Host "  type-check    - Executar type checking"
    Write-Host '  format        - Formatar codigo (black + isort)'
    Write-Host "  autoflake     - Remover imports nao utilizados"
    Write-Host ""
    
    Write-Host "🧹 LIMPEZA:" -ForegroundColor Yellow
    Write-Host '  clean         - Limpar arquivos temporarios (backend)'
    Write-Host "  clean-frontend - Limpar arquivos temporarios do frontend"
    Write-Host "  clean-all     - Limpar TODAS as pastas do projeto"
    Write-Host ""
    
    Write-Host "📚 DOCUMENTACAO:" -ForegroundColor Yellow
    Write-Host "  docs-serve    - Servir documentacao localmente"
    Write-Host "  docs-build    - Construir documentacao"
    Write-Host "  docs-deploy   - Deploy da documentacao"
    Write-Host ""
    
    Write-Host "⚡ COMANDOS COMPOSTOS:" -ForegroundColor Yellow
    Write-Host '  all           - Executar todas as verificacoes (backend + frontend)'
    Write-Host "  all-frontend  - Executar todas as verificacoes do frontend"
    Write-Host ""
    
    Write-Host "📁 ESTRUTURA DE PASTAS:" -ForegroundColor Gray
    Write-Host "  - src/ (codigo principal)" -ForegroundColor Gray
    Write-Host "  - tests/ (testes)" -ForegroundColor Gray
    Write-Host "  - scripts/ (scripts)" -ForegroundColor Gray
    Write-Host '  - docker-compose.yml (PostgreSQL + Keycloak + API)' -ForegroundColor Gray
    Write-Host "  - ../frontend/ (React + Vite)" -ForegroundColor Gray
    Write-Host "  - api_config/ (configuracoes)" -ForegroundColor Gray
    Write-Host ""
    
    Write-Host "🌐 URLs DOS SERVICOS:" -ForegroundColor Cyan
    Write-Host "  - API: http://localhost:8000" -ForegroundColor White
    Write-Host "  - Frontend: http://localhost:3000" -ForegroundColor White
    Write-Host "  - Keycloak: http://localhost:8080" -ForegroundColor White
    Write-Host "  - PostgreSQL: localhost:5433" -ForegroundColor White
    Write-Host ""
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
    "install-frontend" {
        Write-Host "Instalando dependências do frontend..." -ForegroundColor Blue
        Set-Location frontend
        npm install
        Set-Location ..
        Write-Host "Dependências do frontend instaladas!" -ForegroundColor Green
    }
    "test" {
        Write-Host "Executando testes..." -ForegroundColor Blue
        Write-Host "Instalando dependências de desenvolvimento..." -ForegroundColor Yellow
        poetry install --with dev,test
        Write-Host "Executando testes..." -ForegroundColor Yellow
        Invoke-PoetryCommand "pytest"
        Write-Host "Testes concluídos!" -ForegroundColor Green
    }
    "test-cov" {
        Write-Host "Executando testes com coverage..." -ForegroundColor Blue
        Write-Host "Instalando dependências de desenvolvimento..." -ForegroundColor Yellow
        poetry install --with dev,test
        Write-Host "Executando testes com coverage..." -ForegroundColor Yellow
        Invoke-PoetryCommand "pytest --cov=src --cov-report=html --cov-report=term-missing"
        Write-Host "Testes com coverage concluídos!" -ForegroundColor Green
    }
    "lint" {
        Write-Host "Executando linting..." -ForegroundColor Blue
        Write-Host "Instalando dependências de desenvolvimento..." -ForegroundColor Yellow
        poetry install --with dev,test
        Write-Host "Executando linting..." -ForegroundColor Yellow
        poetry run autoflake --remove-all-unused-imports --remove-unused-variables --in-place --recursive src/ tests/ scripts/
        poetry run black src/ tests/ scripts/
        poetry run isort src/ tests/ scripts/
        poetry run flake8 src/ tests/ scripts/
        Write-Host "Linting concluído!" -ForegroundColor Green
    }
    "lint-frontend" {
        Write-Host "Executando linting do frontend..." -ForegroundColor Blue
        Set-Location frontend
        npm run lint:fix
        Set-Location ..
        Write-Host "Linting do frontend concluído!" -ForegroundColor Green
    }
    "type-check" {
        Write-Host "Executando type checking..." -ForegroundColor Blue
        Write-Host "Instalando dependências de desenvolvimento..." -ForegroundColor Yellow
        poetry install --with dev,test
        Write-Host "Executando type checking..." -ForegroundColor Yellow
        Invoke-PoetryCommand "mypy ."
        Write-Host "Type checking concluído!" -ForegroundColor Green
    }
    "format" {
        Write-Host "Formatando código..." -ForegroundColor Blue
        Write-Host "Instalando dependências de desenvolvimento..." -ForegroundColor Yellow
        poetry install --with dev,test
        Write-Host "Executando formatação..." -ForegroundColor Yellow
        poetry run autoflake --remove-all-unused-imports --remove-unused-variables --in-place --recursive src/ tests/ scripts/
        poetry run black src/ tests/ scripts/
        poetry run isort src/ tests/ scripts/
        Write-Host "Código formatado!" -ForegroundColor Green
    }
    "autoflake" {
        Write-Host "Removendo imports não utilizados..." -ForegroundColor Blue
        Write-Host "Instalando dependências de desenvolvimento..." -ForegroundColor Yellow
        poetry install --with dev,test
        Write-Host "Executando autoflake..." -ForegroundColor Yellow
        poetry run autoflake --remove-all-unused-imports --remove-unused-variables --in-place --recursive src/ tests/ scripts/
        Write-Host "Imports não utilizados removidos!" -ForegroundColor Green
    }
    "dev" {
        Write-Host "Iniciando aplicação em modo desenvolvimento..." -ForegroundColor Blue
        Write-Host "🔄 Executando setup automático primeiro..." -ForegroundColor Yellow
        poetry run python scripts/dev_startup.py
        Write-Host "🚀 Iniciando servidor de desenvolvimento..." -ForegroundColor Green
        Invoke-PoetryCommand "uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload"
    }
    "dev-frontend" {
        Write-Host "Iniciando frontend em modo desenvolvimento..." -ForegroundColor Blue
        Set-Location frontend
        npm run dev
        Set-Location ..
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
    "clean-all" {
        Write-Host "Limpando TODAS as pastas do projeto..." -ForegroundColor Blue
        Write-Host "Limpando backend..." -ForegroundColor Yellow
        Get-ChildItem -Recurse -Name "*.pyc" | Remove-Item -Force
        Get-ChildItem -Recurse -Directory -Name "__pycache__" | Remove-Item -Recurse -Force
        Get-ChildItem -Recurse -Directory -Name "*.egg-info" | Remove-Item -Recurse -Force
        Get-ChildItem -Recurse -Directory -Name ".pytest_cache" | Remove-Item -Recurse -Force
        Get-ChildItem -Recurse -Directory -Name ".mypy_cache" | Remove-Item -Recurse -Force
        if (Test-Path "htmlcov") { Remove-Item -Recurse -Force "htmlcov" }
        if (Test-Path ".coverage") { Remove-Item -Force ".coverage" }
        Write-Host "Limpando frontend..." -ForegroundColor Yellow
        Set-Location frontend
        if (Test-Path "node_modules") { Remove-Item -Recurse -Force "node_modules" }
        if (Test-Path "dist") { Remove-Item -Recurse -Force "dist" }
        if (Test-Path ".vite") { Remove-Item -Recurse -Force ".vite" }
        if (Test-Path "coverage") { Remove-Item -Recurse -Force "coverage" }
        npm cache clean --force
        Set-Location ..
        Write-Host "Limpeza completa concluída!" -ForegroundColor Green
    }
    "clean-frontend" {
        Write-Host "Limpando arquivos temporários do frontend..." -ForegroundColor Blue
        Set-Location frontend
        if (Test-Path "node_modules") { Remove-Item -Recurse -Force "node_modules" }
        if (Test-Path "dist") { Remove-Item -Recurse -Force "dist" }
        if (Test-Path ".vite") { Remove-Item -Recurse -Force ".vite" }
        if (Test-Path "coverage") { Remove-Item -Recurse -Force "coverage" }
        npm cache clean --force
        Set-Location ..
        Write-Host "Limpeza do frontend concluída!" -ForegroundColor Green
    }
    "docker-build" {
        Write-Host "Construindo imagem Docker para produção..." -ForegroundColor Blue
        docker build -f Dockerfile -t ia-markdown:prod .
        Write-Host "Imagem Docker de produção construída!" -ForegroundColor Green
    }
    "docker-backend-up" {
        Write-Host "Iniciando backend (PostgreSQL + Keycloak + API)..." -ForegroundColor Blue
        docker-compose up -d
        Write-Host "Backend iniciado!" -ForegroundColor Green
        Write-Host "API: http://localhost:8000" -ForegroundColor Cyan
        Write-Host "Keycloak: http://localhost:8080" -ForegroundColor Cyan
        Write-Host "PostgreSQL: localhost:5433" -ForegroundColor Cyan
    }
    "docker-backend-down" {
        Write-Host "Parando backend..." -ForegroundColor Blue
        docker-compose down
        Write-Host "Backend parado!" -ForegroundColor Green
    }
    "docker-frontend-up" {
        Write-Host "Iniciando frontend..." -ForegroundColor Blue
        Set-Location ../frontend
        docker-compose up -d
        Set-Location ../backend
        Write-Host "Frontend iniciado!" -ForegroundColor Green
        Write-Host "Frontend: http://localhost:3000" -ForegroundColor Cyan
    }
    "docker-frontend-down" {
        Write-Host "Parando frontend..." -ForegroundColor Blue
        Set-Location ../frontend
        docker-compose down
        Set-Location ../backend
        Write-Host "Frontend parado!" -ForegroundColor Green
    }
    "docker-all-up" {
        Write-Host "Iniciando todos os serviços..." -ForegroundColor Blue
        Write-Host "Iniciando backend..." -ForegroundColor Yellow
        docker-compose up -d
        Write-Host "Iniciando frontend..." -ForegroundColor Yellow
        Set-Location ../frontend
        docker-compose up -d
        Set-Location ../backend
        Write-Host "Todos os serviços iniciados!" -ForegroundColor Green
        Write-Host "Frontend: http://localhost:3000" -ForegroundColor Cyan
        Write-Host "API: http://localhost:8000" -ForegroundColor Cyan
    }
    "docker-all-down" {
        Write-Host "Parando todos os serviços..." -ForegroundColor Blue
        docker-compose down
        Set-Location ../frontend
        docker-compose down
        Set-Location ../backend
        Write-Host "Todos os serviços parados!" -ForegroundColor Green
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
        Write-Host "Verificações do backend..." -ForegroundColor Yellow
        poetry run autoflake --remove-all-unused-imports --remove-unused-variables --in-place --recursive src/ tests/ scripts/
        poetry run black src/ tests/ scripts/
        poetry run isort src/ tests/ scripts/
        poetry run flake8 src/ tests/ scripts/
        poetry run mypy src/ tests/ scripts/
        poetry run pytest
        Write-Host "Verificações do frontend..." -ForegroundColor Yellow
        Set-Location frontend
        npm run lint:fix
        npm run type-check
        npm run format
        Set-Location ..
        Write-Host "Todas as verificações concluídas com sucesso!" -ForegroundColor Green
    }
    "all-frontend" {
        Write-Host "Executando todas as verificações do frontend..." -ForegroundColor Blue
        Set-Location frontend
        npm run lint:fix
        npm run type-check
        npm run format
        Set-Location ..
        Write-Host "Todas as verificações do frontend concluídas com sucesso!" -ForegroundColor Green
    }
    default {
        Write-Host "Comando '$Command' não reconhecido." -ForegroundColor Red
        Show-Help
    }
} 