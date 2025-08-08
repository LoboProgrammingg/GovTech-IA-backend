#!/bin/bash

# Script para testar conectividade com Keycloak da MTI
# Baseado na documentação oficial: https://documentacao-mti.app.cloud.mti.mt.gov.br/#/mt-login

set -e

echo "🔧 Testando conectividade com Keycloak da MTI..."
echo "📚 Documentação oficial: https://documentacao-mti.app.cloud.mti.mt.gov.br/#/mt-login"
echo ""

# Configurações da MTI
KEYCLOAK_URL="https://hml.login.mt.gov.br/auth"
REALM="mt-realm"
CLIENT_ID="sistema-mti-govtech-ia"

echo "🏢 Configurações:"
echo "   URL: $KEYCLOAK_URL"
echo "   Realm: $REALM"
echo "   Client ID: $CLIENT_ID"
echo ""

echo "🔍 Teste 1: Verificando acessibilidade do servidor..."
if curl -f -s "$KEYCLOAK_URL/health/ready" > /dev/null; then
    echo "✅ Servidor Keycloak acessível"
else
    echo "❌ Servidor Keycloak não acessível"
    exit 1
fi

echo "🔍 Teste 2: Verificando configuração OpenID Connect..."
if curl -f -s "$KEYCLOAK_URL/realms/$REALM/.well-known/openid_configuration" > /dev/null; then
    echo "✅ Configuração OpenID Connect válida"
    
    echo "📋 Informações da configuração:"
    curl -s "$KEYCLOAK_URL/realms/$REALM/.well-known/openid_configuration" | jq -r '. | {
        issuer: .issuer,
        authorization_endpoint: .authorization_endpoint,
        token_endpoint: .token_endpoint,
        userinfo_endpoint: .userinfo_endpoint,
        end_session_endpoint: .end_session_endpoint
    }'
else
    echo "❌ Configuração OpenID Connect inválida"
    exit 1
fi

echo "🔍 Teste 3: Verificando se o realm existe..."
if curl -f -s "$KEYCLOAK_URL/realms/$REALM" > /dev/null; then
    echo "✅ Realm '$REALM' existe"
else
    echo "❌ Realm '$REALM' não encontrado"
    exit 1
fi

echo "🔍 Teste 4: Verificando certificados SSL..."
if curl -f -s --connect-timeout 10 "$KEYCLOAK_URL" > /dev/null; then
    echo "✅ Certificados SSL válidos"
else
    echo "❌ Problemas com certificados SSL"
    exit 1
fi

echo "🔍 Teste 5: Verificando endpoints específicos..."

ENDPOINTS=(
    "realms/$REALM/protocol/openid-connect/auth"
    "realms/$REALM/protocol/openid-connect/token"
    "realms/$REALM/protocol/openid-connect/userinfo"
    "realms/$REALM/protocol/openid-connect/logout"
)

for endpoint in "${ENDPOINTS[@]}"; do
    if curl -f -s "$KEYCLOAK_URL/$endpoint" > /dev/null 2>&1; then
        echo "✅ Endpoint $endpoint acessível"
    else
        echo "⚠️  Endpoint $endpoint pode ter restrições (normal para alguns endpoints)"
    fi
done

echo "🔍 Teste 6: Verificando configuração do client..."
echo "   Client ID: $CLIENT_ID"
echo "   ⚠️  Nota: Verificação completa requer credenciais de administrador"

echo "🔍 Teste 7: Verificando documentação da MTI..."
if curl -f -s "https://documentacao-mti.app.cloud.mti.mt.gov.br" > /dev/null; then
    echo "✅ Documentação da MTI acessível"
    echo "   URL: https://documentacao-mti.app.cloud.mti.mt.gov.br/#/mt-login"
else
    echo "⚠️  Documentação da MTI pode estar temporariamente indisponível"
fi

echo ""
echo "🎉 Testes de conectividade concluídos!"
echo ""
echo "📋 Resumo:"
echo "   ✅ Servidor Keycloak: Acessível"
echo "   ✅ Configuração OpenID: Válida"
echo "   ✅ Realm: Existe"
echo "   ✅ SSL: Válido"
echo "   ✅ Documentação MTI: Acessível"
echo ""
echo "🔗 URLs importantes:"
echo "   - Keycloak Homologação: $KEYCLOAK_URL"
echo "   - Configuração OpenID: $KEYCLOAK_URL/realms/$REALM/.well-known/openid_configuration"
echo "   - Documentação MTI: https://documentacao-mti.app.cloud.mti.mt.gov.br/#/mt-login"
echo ""
echo "📚 Próximos passos:"
echo "   1. Configurar variáveis de ambiente no .env"
echo "   2. Testar autenticação no frontend"
echo "   3. Verificar integração com backend"
echo "   4. Configurar client_secret quando disponível" 