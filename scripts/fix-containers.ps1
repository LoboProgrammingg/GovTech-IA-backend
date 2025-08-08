# Script simples para corrigir os containers
Write-Host "🔧 Corrigindo containers..." -ForegroundColor Yellow

# Parar tudo
Write-Host "🛑 Parando todos os containers..." -ForegroundColor Red
docker stop $(docker ps -q) 2>$null
docker-compose -f docker/backend/docker-compose.yml down 2>$null
docker-compose -f docker/frontend/docker-compose.yml down 2>$null

# Limpar
Write-Host "🧹 Limpando..." -ForegroundColor Yellow
docker container prune -f
docker system prune -f

# Iniciar backend
Write-Host "🔧 Iniciando backend..." -ForegroundColor Green
docker-compose -f docker/backend/docker-compose.yml up -d --build

# Aguardar
Write-Host "⏳ Aguardando 45 segundos..." -ForegroundColor Yellow
Start-Sleep -Seconds 45

# Iniciar frontend
Write-Host "🎨 Iniciando frontend..." -ForegroundColor Green
docker-compose -f docker/frontend/docker-compose.yml up -d --build

# Aguardar
Write-Host "⏳ Aguardando 30 segundos..." -ForegroundColor Yellow
Start-Sleep -Seconds 30

# Status
Write-Host "🔍 Status dos containers:" -ForegroundColor Cyan
docker ps

Write-Host "✅ Pronto!" -ForegroundColor Green 