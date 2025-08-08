# Script para reiniciar os containers do projeto IA-MARKDOWN
Write-Host "🔄 Reiniciando containers do projeto IA-MARKDOWN..." -ForegroundColor Yellow

# Parar e remover containers existentes
Write-Host "🛑 Parando containers existentes..." -ForegroundColor Red
docker-compose -f docker/backend/docker-compose.yml down
docker-compose -f docker/frontend/docker-compose.yml down

# Remover containers órfãos
Write-Host "🧹 Removendo containers órfãos..." -ForegroundColor Yellow
docker container prune -f

# Limpar volumes não utilizados (opcional)
Write-Host "🗑️ Limpando volumes não utilizados..." -ForegroundColor Yellow
docker volume prune -f

# Reconstruir e iniciar backend
Write-Host "🔧 Iniciando backend..." -ForegroundColor Green
docker-compose -f docker/backend/docker-compose.yml up -d --build

# Aguardar backend estar pronto
Write-Host "⏳ Aguardando backend estar pronto..." -ForegroundColor Yellow
Start-Sleep -Seconds 30

# Verificar status do backend
Write-Host "🔍 Verificando status do backend..." -ForegroundColor Cyan
docker-compose -f docker/backend/docker-compose.yml ps

# Iniciar frontend
Write-Host "🎨 Iniciando frontend..." -ForegroundColor Green
docker-compose -f docker/frontend/docker-compose.yml up -d --build

# Aguardar frontend estar pronto
Write-Host "⏳ Aguardando frontend estar pronto..." -ForegroundColor Yellow
Start-Sleep -Seconds 20

# Verificar status final
Write-Host "🔍 Status final dos containers:" -ForegroundColor Cyan
docker ps

Write-Host "✅ Reinicialização concluída!" -ForegroundColor Green
Write-Host "🌐 Frontend: http://localhost:3000" -ForegroundColor Blue
Write-Host "🔧 Backend: http://localhost:8000" -ForegroundColor Blue
Write-Host "🔐 Keycloak: http://localhost:8080" -ForegroundColor Blue
Write-Host "🗄️ Database: localhost:5433" -ForegroundColor Blue 