Write-Host "Iniciando setup dos vetores..." -ForegroundColor Green

Write-Host "Verificando Docker..." -ForegroundColor Yellow
try {
    docker ps | Out-Null
    Write-Host "Docker OK" -ForegroundColor Green
} catch {
    Write-Host "Docker nao esta rodando" -ForegroundColor Red
    exit 1
}

Write-Host "Verificando banco de dados..." -ForegroundColor Yellow
$dbContainer = docker ps --filter "name=postgres_db_ia_backend" --format "{{.Names}}"
if ($dbContainer) {
    Write-Host "Banco OK" -ForegroundColor Green
} else {
    Write-Host "Iniciando banco..." -ForegroundColor Yellow
    Push-Location "docker/backend"
    docker-compose up -d db
    Start-Sleep -Seconds 30
    Pop-Location
}

Write-Host "Verificando .env..." -ForegroundColor Yellow
if (-not (Test-Path ".env")) {
    Copy-Item "env.example" ".env"
    Write-Host "Arquivo .env criado. Configure as variaveis antes de continuar." -ForegroundColor Red
    exit 1
}

Write-Host "Verificando Python..." -ForegroundColor Yellow
try {
    python --version | Out-Null
    Write-Host "Python OK" -ForegroundColor Green
} catch {
    Write-Host "Python nao encontrado" -ForegroundColor Red
    exit 1
}

Write-Host "Verificando Poetry..." -ForegroundColor Yellow
try {
    poetry --version | Out-Null
    Write-Host "Poetry OK" -ForegroundColor Green
} catch {
    Write-Host "Instalando Poetry..." -ForegroundColor Yellow
    Invoke-WebRequest -Uri https://install.python-poetry.org | python -
    $env:PATH += ";$env:APPDATA\Python\Scripts"
}

Write-Host "Instalando dependencias..." -ForegroundColor Yellow
poetry install

Write-Host "Executando setup..." -ForegroundColor Yellow
poetry run python scripts/setup_database.py

if ($LASTEXITCODE -eq 0) {
    Write-Host "Setup concluido com sucesso!" -ForegroundColor Green
} else {
    Write-Host "Erro no setup" -ForegroundColor Red
    exit 1
}

Write-Host "Próximos passos:" -ForegroundColor Yellow
Write-Host "1. cd docker/backend" -ForegroundColor White
Write-Host "2. docker-compose up api" -ForegroundColor White
Write-Host "3. Acesse: http://localhost:8000/docs" -ForegroundColor White 