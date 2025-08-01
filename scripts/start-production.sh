#!/bin/bash

echo "🚀 INICIANDO IA-MARKDOWN EM PRODUÇÃO"
echo "======================================"

# Verificar se o Docker está instalado
if ! command -v docker &> /dev/null; then
    echo "❌ Docker não encontrado. Instale o Docker primeiro."
    exit 1
fi

# Verificar se o Docker Compose está instalado
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose não encontrado. Instale o Docker Compose primeiro."
    exit 1
fi

# Parar containers existentes
echo "🛑 Parando containers existentes..."
docker-compose -f docker/docker-compose.yml down

# Remover volumes se necessário (descomente se quiser limpar tudo)
# echo "🧹 Removendo volumes..."
# docker-compose -f docker/docker-compose.yml down -v

# Build das imagens
echo "🔨 Fazendo build das imagens..."
docker-compose -f docker/docker-compose.yml build --no-cache

# Iniciar serviços
echo "🚀 Iniciando serviços..."
docker-compose -f docker/docker-compose.yml up -d

# Aguardar serviços estarem prontos
echo "⏳ Aguardando serviços estarem prontos..."
sleep 30

# Verificar status dos serviços
echo "🔍 Verificando status dos serviços..."
docker-compose -f docker/docker-compose.yml ps

# Configurar Keycloak
echo "🔧 Configurando Keycloak..."
node scripts/setup-keycloak.js

echo ""
echo "🎉 SISTEMA INICIADO COM SUCESSO!"
echo "=================================="
echo ""
echo "📋 URLs de acesso:"
echo "   Frontend: http://localhost:3000"
echo "   API: http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo "   Keycloak: http://localhost:8080"
echo "   PgAdmin: http://localhost:5050"
echo ""
echo "🔐 Credenciais:"
echo "   Keycloak Admin: admin / admin"
echo "   Usuário Admin: admin / admin123"
echo "   PostgreSQL: api_user / api_ia_mti"
echo "   PgAdmin: admin@example.com / admin"
echo ""
echo "📊 Monitoramento:"
echo "   Logs: docker-compose -f docker/docker-compose.yml logs -f"
echo "   Status: docker-compose -f docker/docker-compose.yml ps"
echo "   Parar: docker-compose -f docker/docker-compose.yml down"
echo ""
echo "🔗 Próximos passos:"
echo "   1. Acesse http://localhost:3000"
echo "   2. Faça login com admin / admin123"
echo "   3. Teste o chat com IA"
echo "   4. Configure usuários no Keycloak"
echo "" 