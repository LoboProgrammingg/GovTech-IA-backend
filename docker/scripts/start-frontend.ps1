Write-Host "Starting IA-MARKDOWN Frontend..." -ForegroundColor Green

Write-Host "Checking network..." -ForegroundColor Yellow
$networkExists = docker network ls --format "table {{.Name}}" | findstr "docker_ia-network-dev"

if (-not $networkExists) {
    Write-Host "Creating network..." -ForegroundColor Yellow
    docker network create ia-network-dev --subnet=172.21.0.0/16
}

Write-Host "Starting frontend service..." -ForegroundColor Yellow
docker-compose -f docker/frontend/docker-compose.yml up -d --build

Write-Host "Frontend started successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "Services available at:" -ForegroundColor Cyan
Write-Host "   Frontend: http://localhost:3000" -ForegroundColor White
Write-Host ""
Write-Host "Container status:" -ForegroundColor Cyan
docker-compose -f docker/frontend/docker-compose.yml ps 