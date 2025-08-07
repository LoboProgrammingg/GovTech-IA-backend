# ===========================================
# IA-MARKDOWN - Create Network
# ===========================================

Write-Host "Creating network for IA-MARKDOWN..." -ForegroundColor Green

# Create the network (same as docker-compose-funcionando.yml)
docker network create ia-network-dev --subnet=172.21.0.0/16

Write-Host "Network 'ia-network-dev' created successfully!" -ForegroundColor Green
Write-Host "Network details:" -ForegroundColor Cyan
docker network ls | findstr ia-network-dev 