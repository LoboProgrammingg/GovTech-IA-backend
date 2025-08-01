@echo off
echo 🚀 Iniciando sistema IA-MARKDOWN sem healthchecks...

echo 📦 Parando containers existentes...
docker-compose -f docker/docker-compose.dev.yml down

echo 🧹 Limpando cache do Docker...
docker system prune -f

echo 🔥 Iniciando todos os serviços...
docker-compose -f docker/docker-compose.dev.yml up -d

echo ⏳ Aguardando Keycloak estar pronto...
timeout /t 45 /nobreak >nul

echo 🔐 Configurando Keycloak COMPLETO...
node docker/setup-keycloak-working.js

echo ✅ Sistema iniciado! Acesse:
echo 🌐 Frontend: http://localhost:3000
echo 🔐 Keycloak: http://localhost:8080
echo 🐍 API: http://localhost:8000
echo 🗄️  PostgreSQL: localhost:5433

echo 📊 Status dos containers:
docker-compose -f docker/docker-compose.dev.yml ps

echo 🎯 Para ver logs em tempo real:
echo docker-compose -f docker/docker-compose.dev.yml logs -f