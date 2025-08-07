Write-Host "Starting IA-MARKDOWN Backend..." -ForegroundColor Green

Write-Host "Checking network..." -ForegroundColor Yellow
$networkExists = docker network ls --format "table {{.Name}}" | findstr "docker_ia-network-dev"

if (-not $networkExists) {
    Write-Host "Creating network..." -ForegroundColor Yellow
    docker network create ia-network-dev --subnet=172.21.0.0/16
}

Write-Host "Starting backend services..." -ForegroundColor Yellow
docker-compose -f docker/backend/docker-compose.yml up -d --build

Write-Host "Backend started successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "Services available at:" -ForegroundColor Cyan
Write-Host "   API: http://localhost:8000" -ForegroundColor White
Write-Host "   Keycloak: http://localhost:8080" -ForegroundColor White
Write-Host "   PostgreSQL: localhost:5433" -ForegroundColor White
Write-Host ""
Write-Host "Container status:" -ForegroundColor Cyan
docker-compose -f docker/backend/docker-compose.yml ps 