#!/bin/bash

#!/bin/bash

# Script de configuração do Keycloak para MTI
# Baseado na documentação oficial: https://documentacao-mti.app.cloud.mti.mt.gov.br/#/mt-login
# Configurações para ambiente de homologação

set -e

echo "🔧 Configurando Keycloak para MTI - Ambiente de Homologação..."
echo "📚 Baseado na documentação oficial da MTI"
echo "🌐 URL: https://documentacao-mti.app.cloud.mti.mt.gov.br/#/mt-login"

# Aguardar o Keycloak estar pronto
echo "⏳ Aguardando Keycloak estar pronto..."
until curl -f http://localhost:8080/health/ready; do
    echo "Keycloak ainda não está pronto, aguardando..."
    sleep 10
done

echo "✅ Keycloak está pronto!"

# Obter token de admin
echo "🔑 Obtendo token de administrador..."
ADMIN_TOKEN=$(curl -s -X POST http://localhost:8080/realms/master/protocol/openid-connect/token \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=admin" \
    -d "password=admin" \
    -d "grant_type=password" \
    -d "client_id=admin-cli" | jq -r '.access_token')

if [ "$ADMIN_TOKEN" = "null" ] || [ -z "$ADMIN_TOKEN" ]; then
    echo "❌ Falha ao obter token de administrador"
    exit 1
fi

echo "✅ Token de administrador obtido"

# Configurar realm MTI (usando mt-realm existente)
echo "🏢 Configurando realm MTI (mt-realm)..."
curl -s -X PUT http://localhost:8080/admin/realms/mt-realm \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "enabled": true,
        "displayName": "MTI - Mato Grosso Informática",
        "displayNameHtml": "<div class=\"kc-logo-text\"><span>MTI</span></div>",
        "attributes": {
            "organization": "MTI",
            "organizationUrl": "https://mti.mt.gov.br",
            "contactEmail": "ti@mti.mt.gov.br"
        },
        "loginTheme": "keycloak",
        "accountTheme": "keycloak",
        "adminTheme": "keycloak",
        "emailTheme": "keycloak",
        "passwordPolicy": "length(8) and upperCase(1) and lowerCase(1) and digits(1) and specialChars(1)",
        "bruteForceDetection": {
            "enabled": true,
            "permanentLockout": false,
            "maxLoginFailures": 5,
            "minimumQuickLoginWait": 30,
            "waitIncrement": 60,
            "quickLoginCheckMilliSeconds": 1000,
            "maxFailureWaitSeconds": 900
        },
        "ssoSessionIdleTimeout": 1800,
        "ssoSessionMaxLifespan": 36000,
        "ssoSessionIdleTimeoutRememberMe": 0,
        "ssoSessionMaxLifespanRememberMe": 0,
        "offlineSessionIdleTimeout": 2592000,
        "offlineSessionMaxLifespanEnabled": false,
        "offlineSessionMaxLifespan": 5184000,
        "clientSessionIdleTimeout": 0,
        "clientSessionMaxLifespan": 0,
        "clientOfflineSessionIdleTimeout": 0,
        "clientOfflineSessionMaxLifespan": 0,
        "accessTokenLifespan": 300,
        "accessTokenLifespanForImplicitFlow": 900,
        "accessCodeLifespan": 60,
        "accessCodeLifespanUserAction": 300,
        "accessCodeLifespanLogin": 1800,
        "actionTokenGeneratedByUserLifespan": 300,
        "actionTokenGeneratedByAdminLifespan": 43200,
        "oauth2DeviceCodeLifespan": 600,
        "oauth2DevicePollingInterval": 5,
        "enabledEventTypes": [
            "LOGIN",
            "LOGOUT",
            "LOGIN_ERROR",
            "REGISTER",
            "REGISTER_ERROR",
            "UPDATE_PROFILE",
            "UPDATE_PROFILE_ERROR",
            "RESET_PASSWORD",
            "RESET_PASSWORD_ERROR",
            "REMOVE_FEDERATION_USER",
            "REMOVE_FEDERATION_USER_ERROR",
            "REVOKE_GRANT",
            "REVOKE_GRANT_ERROR",
            "SEND_VERIFY_EMAIL",
            "SEND_VERIFY_EMAIL_ERROR",
            "VERIFY_EMAIL",
            "VERIFY_EMAIL_ERROR",
            "REMOVE_TOTP",
            "REMOVE_TOTP_ERROR",
            "UPDATE_TOTP",
            "UPDATE_TOTP_ERROR",
            "CODE_TO_TOKEN",
            "CODE_TO_TOKEN_ERROR",
            "CLIENT_LOGIN",
            "CLIENT_LOGIN_ERROR",
            "CLIENT_INITIATED_ACCOUNT_LINKING",
            "CLIENT_INITIATED_ACCOUNT_LINKING_ERROR",
            "TOKEN_EXCHANGE",
            "TOKEN_EXCHANGE_ERROR",
            "PERMISSION_TOKEN",
            "PERMISSION_TOKEN_ERROR"
        ],
        "eventsEnabled": true,
        "eventsExpiration": 0,
        "eventsListeners": [
            "jboss-logging"
        ],
        "adminEventsEnabled": true,
        "adminEventsDetailsEnabled": true,
        "identityProviders": [],
        "identityProviderMappers": [],
        "internationalizationEnabled": false,
        "supportedLocales": [],
        "defaultLocale": "pt-BR",
        "authenticationFlows": [],
        "authenticatorConfig": [],
        "requiredActions": [],
        "browserFlow": "browser",
        "registrationFlow": "registration",
        "directGrantFlow": "direct grant",
        "resetCredentialsFlow": "reset credentials",
        "clientAuthenticationFlow": "clients",
        "dockerAuthenticationFlow": "docker auth",
        "attributes": {
            "cibaBackchannelTokenDeliveryMode": "poll",
            "cibaExpiresIn": "120",
            "cibaInterval": "5",
            "cibaAuthRequestedUserHint": "login_hint",
            "parRequestUriLifespan": "60",
            "requirePushedAuthorizationRequests": "false",
            "clientOfflineSessionMaxLifespan": "0",
            "clientSessionIdleTimeout": "0",
            "clientSessionMaxLifespan": "0",
            "clientOfflineSessionIdleTimeout": "0",
            "revokeRefreshToken": "false",
            "refreshTokenMaxReuse": "0",
            "accessTokenMaxLifespan": "300",
            "accessTokenLifespanForImplicitFlow": "900",
            "ssoSessionIdleTimeoutRememberMe": "0",
            "ssoSessionMaxLifespanRememberMe": "0",
            "ssoSessionMaxLifespan": "36000",
            "ssoSessionIdleTimeout": "1800",
            "offlineSessionMaxLifespan": "5184000",
            "offlineSessionIdleTimeout": "2592000",
            "accessCodeLifespanUserAction": "300",
            "accessCodeLifespanLogin": "1800",
            "accessCodeLifespan": "60",
            "actionTokenGeneratedByUserLifespan": "300",
            "actionTokenGeneratedByAdminLifespan": "43200",
            "oauth2DeviceCodeLifespan": "600",
            "oauth2DevicePollingInterval": "5"
        }
    }'

echo "✅ Realm MTI criado"

# Configurar client para a aplicação MTI
echo "🔐 Configurando client para a aplicação MTI..."
curl -s -X POST http://localhost:8080/admin/realms/mt-realm/clients \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "clientId": "sistema-mti-govtech-ia",
        "enabled": true,
        "publicClient": true,
        "standardFlowEnabled": true,
        "implicitFlowEnabled": false,
        "directAccessGrantsEnabled": true,
        "serviceAccountsEnabled": false,
        "redirectUris": [
            "http://localhost:3000/*",
            "http://localhost:3000",
            "http://localhost:3000/silent-check-sso.html",
            "https://documentacao-mti.app.cloud.mti.mt.gov.br/*",
            "https://documentacao-mti.app.cloud.mti.mt.gov.br"
        ],
        "webOrigins": [
            "http://localhost:3000",
            "https://documentacao-mti.app.cloud.mti.mt.gov.br"
        ],
        "attributes": {
            "saml.assertion.signature": "false",
            "saml.force.post.binding": "false",
            "saml.multivalued.roles": "false",
            "saml.encrypt": "false",
            "saml.server.signature": "false",
            "saml.server.signature.keyinfo.ext": "false",
            "exclude.session.state.from.auth.response": "false",
            "saml_force_name_id_format": "false",
            "saml.client.signature": "false",
            "tls.client.certificate.bound.access.tokens": "false",
            "saml.authnstatement": "false",
            "display.on.consent.screen": "false",
            "saml.onetimeuse.condition": "false"
        },
        "protocolMappers": [
            {
                "name": "email",
                "protocol": "openid-connect",
                "protocolMapper": "oidc-usermodel-property-mapper",
                "config": {
                    "userinfo.token.claim": "true",
                    "user.attribute": "email",
                    "id.token.claim": "true",
                    "access.token.claim": "true",
                    "claim.name": "email",
                    "jsonType.label": "String"
                }
            },
            {
                "name": "full_name",
                "protocol": "openid-connect",
                "protocolMapper": "oidc-usermodel-property-mapper",
                "config": {
                    "userinfo.token.claim": "true",
                    "user.attribute": "full_name",
                    "id.token.claim": "true",
                    "access.token.claim": "true",
                    "claim.name": "full_name",
                    "jsonType.label": "String"
                }
            },
            {
                "name": "department",
                "protocol": "openid-connect",
                "protocolMapper": "oidc-usermodel-property-mapper",
                "config": {
                    "userinfo.token.claim": "true",
                    "user.attribute": "department",
                    "id.token.claim": "true",
                    "access.token.claim": "true",
                    "claim.name": "department",
                    "jsonType.label": "String"
                }
            },
            {
                "name": "employee_id",
                "protocol": "openid-connect",
                "protocolMapper": "oidc-usermodel-property-mapper",
                "config": {
                    "userinfo.token.claim": "true",
                    "user.attribute": "employee_id",
                    "id.token.claim": "true",
                    "access.token.claim": "true",
                    "claim.name": "employee_id",
                    "jsonType.label": "String"
                }
            }
        ]
    }'

echo "✅ Client criado"

# Configurar client para o backend (confidential)
echo "🔐 Configurando client para o backend..."
curl -s -X POST http://localhost:8080/admin/realms/mt-realm/clients \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "clientId": "sistema-mti-govtech-ia-backend",
        "enabled": true,
        "publicClient": false,
        "standardFlowEnabled": false,
        "implicitFlowEnabled": false,
        "directAccessGrantsEnabled": false,
        "serviceAccountsEnabled": true,
        "clientAuthenticatorType": "client-secret",
        "secret": "mti-backend-secret-2024",
        "attributes": {
            "saml.assertion.signature": "false",
            "saml.force.post.binding": "false",
            "saml.multivalued.roles": "false",
            "saml.encrypt": "false",
            "saml.server.signature": "false",
            "saml.server.signature.keyinfo.ext": "false",
            "exclude.session.state.from.auth.response": "false",
            "saml_force_name_id_format": "false",
            "saml.client.signature": "false",
            "tls.client.certificate.bound.access.tokens": "false",
            "saml.authnstatement": "false",
            "display.on.consent.screen": "false",
            "saml.onetimeuse.condition": "false"
        }
    }'

echo "✅ Client backend criado"

# Criar roles
echo "👥 Criando roles da MTI..."
ROLES=("admin" "gerente" "analista" "usuario" "consultor" "auditor")

for role in "${ROLES[@]}"; do
    curl -s -X POST http://localhost:8080/admin/realms/mti/roles \
        -H "Authorization: Bearer $ADMIN_TOKEN" \
        -H "Content-Type: application/json" \
        -d "{
            \"name\": \"$role\",
            \"description\": \"Role $role da MTI\",
            \"composite\": false,
            \"clientRole\": false,
            \"attributes\": {}
        }"
    echo "✅ Role $role criada"
done

# Criar grupos organizacionais
echo "🏢 Criando grupos organizacionais..."
GROUPS=(
    "UGGOV:Unidade de Gestão de Governança"
    "UGPRO:Unidade de Gestão de Projetos"
    "UNIJUR:Unidade Jurídica"
    "UNICRS:Unidade de Conformidade, Riscos e Segurança"
    "ASSCOM:Assessoria de Comunicação"
    "OUVIDORIA:Ouvidoria e Transparência"
    "GADP:Diretoria Administrativa"
    "DTIC:Diretoria de Tecnologia da Informação e Comunicação"
    "DRC:Diretoria de Relacionamento com Cliente"
)

for group in "${GROUPS[@]}"; do
    IFS=':' read -r groupId groupName <<< "$group"
    curl -s -X POST http://localhost:8080/admin/realms/mti/groups \
        -H "Authorization: Bearer $ADMIN_TOKEN" \
        -H "Content-Type: application/json" \
        -d "{
            \"name\": \"$groupName\",
            \"attributes\": {
                \"groupId\": [\"$groupId\"],
                \"organization\": [\"MTI\"]
            }
        }"
    echo "✅ Grupo $groupName criado"
done

# Criar usuários de exemplo
echo "👤 Criando usuários de exemplo..."

# Usuário Admin
curl -s -X POST http://localhost:8080/admin/realms/mt-realm/users \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "username": "admin.mti",
        "enabled": true,
        "emailVerified": true,
        "firstName": "Administrador",
        "lastName": "MTI",
        "email": "admin@mti.mt.gov.br",
        "attributes": {
            "full_name": ["Administrador MTI"],
            "department": ["UGGOV"],
            "employee_id": ["MTI001"],
            "organization": ["MTI"],
            "phone": ["+55 65 99999-9999"]
        },
        "credentials": [
            {
                "type": "password",
                "value": "Admin@2024",
                "temporary": false
            }
        ],
        "groups": ["UGGOV:Unidade de Gestão de Governança"]
    }'

# Adicionar role admin ao usuário admin
ADMIN_USER_ID=$(curl -s -X GET "http://localhost:8080/admin/realms/mt-realm/users?username=admin.mti" \
    -H "Authorization: Bearer $ADMIN_TOKEN" | jq -r '.[0].id')

ADMIN_ROLE_ID=$(curl -s -X GET "http://localhost:8080/admin/realms/mt-realm/roles/admin" \
    -H "Authorization: Bearer $ADMIN_TOKEN" | jq -r '.id')

curl -s -X POST "http://localhost:8080/admin/realms/mt-realm/users/$ADMIN_USER_ID/role-mappings/realm" \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d "[{\"id\":\"$ADMIN_ROLE_ID\",\"name\":\"admin\"}]"

echo "✅ Usuário admin criado"

# Usuário Gerente
curl -s -X POST http://localhost:8080/admin/realms/mti/users \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "username": "gerente.mti",
        "enabled": true,
        "emailVerified": true,
        "firstName": "Gerente",
        "lastName": "MTI",
        "email": "gerente@mti.mt.gov.br",
        "attributes": {
            "full_name": ["Gerente MTI"],
            "department": ["UGGOV"],
            "employee_id": ["MTI002"],
            "organization": ["MTI"],
            "phone": ["+55 65 99999-9998"]
        },
        "credentials": [
            {
                "type": "password",
                "value": "Gerente@2024",
                "temporary": false
            }
        ],
        "groups": ["UGGOV:Unidade de Gestão de Governança"]
    }'

# Adicionar role gerente
GERENTE_USER_ID=$(curl -s -X GET "http://localhost:8080/admin/realms/mti/users?username=gerente.mti" \
    -H "Authorization: Bearer $ADMIN_TOKEN" | jq -r '.[0].id')

GERENTE_ROLE_ID=$(curl -s -X GET "http://localhost:8080/admin/realms/mti/roles/gerente" \
    -H "Authorization: Bearer $ADMIN_TOKEN" | jq -r '.id')

curl -s -X POST "http://localhost:8080/admin/realms/mti/users/$GERENTE_USER_ID/role-mappings/realm" \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d "[{\"id\":\"$GERENTE_ROLE_ID\",\"name\":\"gerente\"}]"

echo "✅ Usuário gerente criado"

# Usuário Analista
curl -s -X POST http://localhost:8080/admin/realms/mti/users \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "username": "analista.mti",
        "enabled": true,
        "emailVerified": true,
        "firstName": "Analista",
        "lastName": "MTI",
        "email": "analista@mti.mt.gov.br",
        "attributes": {
            "full_name": ["Analista MTI"],
            "department": ["DTIC"],
            "employee_id": ["MTI003"],
            "organization": ["MTI"],
            "phone": ["+55 65 99999-9997"]
        },
        "credentials": [
            {
                "type": "password",
                "value": "Analista@2024",
                "temporary": false
            }
        ],
        "groups": ["DTIC:Diretoria de Tecnologia da Informação e Comunicação"]
    }'

# Adicionar role analista
ANALISTA_USER_ID=$(curl -s -X GET "http://localhost:8080/admin/realms/mti/users?username=analista.mti" \
    -H "Authorization: Bearer $ADMIN_TOKEN" | jq -r '.[0].id')

ANALISTA_ROLE_ID=$(curl -s -X GET "http://localhost:8080/admin/realms/mti/roles/analista" \
    -H "Authorization: Bearer $ADMIN_TOKEN" | jq -r '.id')

curl -s -X POST "http://localhost:8080/admin/realms/mti/users/$ANALISTA_USER_ID/role-mappings/realm" \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d "[{\"id\":\"$ANALISTA_ROLE_ID\",\"name\":\"analista\"}]"

echo "✅ Usuário analista criado"

# Usuário Consultor
curl -s -X POST http://localhost:8080/admin/realms/mti/users \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "username": "consultor.mti",
        "enabled": true,
        "emailVerified": true,
        "firstName": "Consultor",
        "lastName": "MTI",
        "email": "consultor@mti.mt.gov.br",
        "attributes": {
            "full_name": ["Consultor MTI"],
            "department": ["UNICRS"],
            "employee_id": ["MTI004"],
            "organization": ["MTI"],
            "phone": ["+55 65 99999-9996"]
        },
        "credentials": [
            {
                "type": "password",
                "value": "Consultor@2024",
                "temporary": false
            }
        ],
        "groups": ["UNICRS:Unidade de Conformidade, Riscos e Segurança"]
    }'

# Adicionar role consultor
CONSULTOR_USER_ID=$(curl -s -X GET "http://localhost:8080/admin/realms/mti/users?username=consultor.mti" \
    -H "Authorization: Bearer $ADMIN_TOKEN" | jq -r '.[0].id')

CONSULTOR_ROLE_ID=$(curl -s -X GET "http://localhost:8080/admin/realms/mti/roles/consultor" \
    -H "Authorization: Bearer $ADMIN_TOKEN" | jq -r '.id')

curl -s -X POST "http://localhost:8080/admin/realms/mti/users/$CONSULTOR_USER_ID/role-mappings/realm" \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d "[{\"id\":\"$CONSULTOR_ROLE_ID\",\"name\":\"consultor\"}]"

echo "✅ Usuário consultor criado"

# Configurar tema personalizado (opcional)
echo "🎨 Configurando tema personalizado..."
curl -s -X PUT http://localhost:8080/admin/realms/mti \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "loginTheme": "keycloak",
        "accountTheme": "keycloak",
        "adminTheme": "keycloak",
        "emailTheme": "keycloak",
        "attributes": {
            "organization": "MTI",
            "organizationUrl": "https://mti.mt.gov.br",
            "contactEmail": "ti@mti.mt.gov.br",
            "displayName": "MTI - Mato Grosso Informática"
        }
    }'

echo "✅ Tema configurado"

echo "🎉 Configuração do Keycloak para MTI concluída com sucesso!"
echo ""
echo "📋 Resumo da configuração:"
echo "🏢 Realm: mt-realm (ambiente de homologação)"
echo "🔐 Client Frontend: sistema-mti-govtech-ia (public)"
echo "🔐 Client Backend: sistema-mti-govtech-ia-backend (confidential)"
echo "👥 Roles criadas: admin, gerente, analista, usuario, consultor, auditor"
echo "🏢 Grupos criados: UGGOV, UGPRO, UNIJUR, UNICRS, ASSCOM, OUVIDORIA, GADP, DTIC, DRC"
echo ""
echo "👤 Usuários de exemplo criados:"
echo "   - admin.mti / Admin@2024 (Role: admin)"
echo "   - gerente.mti / Gerente@2024 (Role: gerente)"
echo "   - analista.mti / Analista@2024 (Role: analista)"
echo "   - consultor.mti / Consultor@2024 (Role: consultor)"
echo ""
echo "🔗 URLs importantes:"
echo "   - Keycloak Homologação: https://hml.login.mt.gov.br/auth"
echo "   - Keycloak Admin: https://hml.login.mt.gov.br/auth/admin"
echo "   - Keycloak Login: https://hml.login.mt.gov.br/auth/realms/mt-realm/protocol/openid-connect/auth"
echo "   - Documentação MTI: https://documentacao-mti.app.cloud.mti.mt.gov.br/#/mt-login"
echo "   - Frontend: http://localhost:3000"
echo "   - Backend API: http://localhost:8000"
echo ""
echo "📚 Documentação oficial: https://documentacao-mti.app.cloud.mti.mt.gov.br/#/mt-login" 