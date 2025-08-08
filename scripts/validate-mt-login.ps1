# Script PowerShell para validar configuração do MT Login
# Execute este script no PowerShell

Write-Host "🚀 Iniciando validação da configuração do MT Login..." -ForegroundColor Green
Write-Host "=" * 60 -ForegroundColor Cyan

# Verificar se estamos no diretório correto
if (-not (Test-Path "pyproject.toml")) {
    Write-Host "❌ Erro: Execute este script no diretório raiz do projeto" -ForegroundColor Red
    Write-Host "💡 Navegue para o diretório que contém pyproject.toml" -ForegroundColor Yellow
    exit 1
}

# Verificar se o arquivo .env existe
if (-not (Test-Path ".env")) {
    Write-Host "⚠️ Arquivo .env não encontrado" -ForegroundColor Yellow
    Write-Host "💡 Copiando arquivo de exemplo..." -ForegroundColor Yellow
    
    if (Test-Path "env.homologation.example") {
        Copy-Item "env.homologation.example" ".env"
        Write-Host "✅ Arquivo .env criado a partir do exemplo" -ForegroundColor Green
        Write-Host "⚠️ Configure as variáveis no arquivo .env antes de continuar" -ForegroundColor Yellow
        exit 1
    } else {
        Write-Host "❌ Arquivo env.homologation.example não encontrado" -ForegroundColor Red
        exit 1
    }
}

# Verificar se Python está instalado
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python encontrado: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python não encontrado" -ForegroundColor Red
    Write-Host "💡 Instale Python 3.11+ e adicione ao PATH" -ForegroundColor Yellow
    exit 1
}

# Verificar se httpx está instalado
try {
    python -c "import httpx" 2>$null
    Write-Host "✅ httpx encontrado" -ForegroundColor Green
} catch {
    Write-Host "📦 Instalando httpx..." -ForegroundColor Yellow
    try {
        pip install httpx
        Write-Host "✅ httpx instalado" -ForegroundColor Green
    } catch {
        Write-Host "⚠️ Erro ao instalar httpx, tentando continuar..." -ForegroundColor Yellow
    }
}

# Executar validação
Write-Host "🔍 Executando validação..." -ForegroundColor Cyan
try {
    python scripts/validate-mt-login-basic.py
    $exitCode = $LASTEXITCODE
} catch {
    Write-Host "❌ Erro ao executar validação: $_" -ForegroundColor Red
    $exitCode = 1
}

# Resultado final
Write-Host "=" * 60 -ForegroundColor Cyan
if ($exitCode -eq 0) {
    Write-Host "🎉 Validação concluída com sucesso!" -ForegroundColor Green
    Write-Host "💡 Agora você pode iniciar o sistema:" -ForegroundColor Cyan
    Write-Host "   docker-compose -f docker/backend/docker-compose.yml up -d" -ForegroundColor White
    Write-Host "   docker-compose -f docker/frontend/docker-compose.yml up -d" -ForegroundColor White
} else {
    Write-Host "⚠️ Validação falhou. Verifique as configurações." -ForegroundColor Yellow
    Write-Host "💡 Verifique:" -ForegroundColor Cyan
    Write-Host "   1. Arquivo .env configurado corretamente" -ForegroundColor White
    Write-Host "   2. Conectividade com a internet" -ForegroundColor White
    Write-Host "   3. URLs do MT Login acessíveis" -ForegroundColor White
}

exit $exitCode 