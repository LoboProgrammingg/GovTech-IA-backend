# Script para testar conectividade com Keycloak da MTI
# Baseado na documentação oficial: https://documentacao-mti.app.cloud.mti.mt.gov.br/#/mt-login

Write-Host "Testando conectividade com Keycloak da MTI..." -ForegroundColor Cyan
Write-Host "Documentacao oficial: https://documentacao-mti.app.cloud.mti.mt.gov.br/#/mt-login" -ForegroundColor Yellow
Write-Host ""

# Configurações da MTI
$KEYCLOAK_URL = "https://hml.login.mt.gov.br/auth"
$REALM = "mt-realm"
$CLIENT_ID = "sistema-mti-govtech-ia"

# Possíveis realms para testar
$POSSIBLE_REALMS = @("mt-realm", "master", "mti", "mt", "homologacao")

Write-Host "Configuracoes:" -ForegroundColor Green
Write-Host "   URL: $KEYCLOAK_URL" -ForegroundColor White
Write-Host "   Realm: $REALM" -ForegroundColor White
Write-Host "   Client ID: $CLIENT_ID" -ForegroundColor White
Write-Host ""

# Função para fazer requisições HTTP
function Test-Url {
    param(
        [string]$Url,
        [string]$Description
    )
    
    try {
        $response = Invoke-WebRequest -Uri $Url -Method GET -TimeoutSec 10 -UseBasicParsing
        if ($response.StatusCode -eq 200) {
            Write-Host "✅ $Description" -ForegroundColor Green
            return $true
        } else {
            Write-Host "❌ $Description (Status: $($response.StatusCode))" -ForegroundColor Red
            return $false
        }
    } catch {
        Write-Host "❌ $Description (Erro: $($_.Exception.Message))" -ForegroundColor Red
        return $false
    }
}

# Teste 1: Verificar se o servidor está acessível
Write-Host "Teste 1: Verificando acessibilidade do servidor..." -ForegroundColor Cyan
$test1 = Test-Url -Url "$KEYCLOAK_URL/health/ready" -Description "Servidor Keycloak health check"

if (-not $test1) {
    Write-Host "Health check nao disponivel, testando servidor basico..." -ForegroundColor Yellow
    $test1 = Test-Url -Url $KEYCLOAK_URL -Description "Servidor Keycloak basico"
    if (-not $test1) {
        Write-Host "Falha no teste 1: Servidor nao acessivel" -ForegroundColor Red
        exit 1
    }
}

# Teste 2: Verificar configuração OpenID Connect
Write-Host "Teste 2: Verificando configuracao OpenID Connect..." -ForegroundColor Cyan

$foundRealm = $null
$openidUrl = $null

# Testar diferentes realms
foreach ($testRealm in $POSSIBLE_REALMS) {
    $testOpenidUrl = "$KEYCLOAK_URL/realms/$testRealm/.well-known/openid_configuration"
    Write-Host "   Testando realm: $testRealm" -ForegroundColor White
    
    try {
        $response = Invoke-WebRequest -Uri $testOpenidUrl -Method GET -TimeoutSec 5 -UseBasicParsing -ErrorAction SilentlyContinue
        if ($response.StatusCode -eq 200) {
            $foundRealm = $testRealm
            $openidUrl = $testOpenidUrl
            Write-Host "   Realm encontrado: $testRealm" -ForegroundColor Green
            break
        }
    } catch {
        # Continua testando outros realms
    }
}

if ($foundRealm) {
    $REALM = $foundRealm
    Write-Host "Configuracao OpenID Connect valida para realm: $REALM" -ForegroundColor Green
    
    Write-Host "Informacoes da configuracao:" -ForegroundColor Yellow
    try {
        $openidConfig = Invoke-RestMethod -Uri $openidUrl -Method GET -TimeoutSec 10
        Write-Host "   Issuer: $($openidConfig.issuer)" -ForegroundColor White
        Write-Host "   Authorization Endpoint: $($openidConfig.authorization_endpoint)" -ForegroundColor White
        Write-Host "   Token Endpoint: $($openidConfig.token_endpoint)" -ForegroundColor White
        Write-Host "   Userinfo Endpoint: $($openidConfig.userinfo_endpoint)" -ForegroundColor White
        Write-Host "   End Session Endpoint: $($openidConfig.end_session_endpoint)" -ForegroundColor White
    } catch {
        Write-Host "   Nao foi possivel obter detalhes da configuracao" -ForegroundColor Yellow
    }
} else {
    Write-Host "Nenhum realm valido encontrado. Realms testados: $($POSSIBLE_REALMS -join ', ')" -ForegroundColor Red
    Write-Host "Verifique se o realm correto foi configurado no Keycloak da MTI" -ForegroundColor Yellow
    exit 1
}

# Teste 3: Verificar se o realm existe
Write-Host "Teste 3: Verificando se o realm existe..." -ForegroundColor Cyan
$test3 = Test-Url -Url "$KEYCLOAK_URL/realms/$REALM" -Description "Realm '$REALM' existe"

if (-not $test3) {
    Write-Host "Falha no teste 3" -ForegroundColor Red
    exit 1
}

# Teste 4: Verificar certificados SSL
Write-Host "Teste 4: Verificando certificados SSL..." -ForegroundColor Cyan
$test4 = Test-Url -Url $KEYCLOAK_URL -Description "Certificados SSL validos"

if (-not $test4) {
    Write-Host "Falha no teste 4" -ForegroundColor Red
    exit 1
}

# Teste 5: Verificar endpoints específicos
Write-Host "Teste 5: Verificando endpoints especificos..." -ForegroundColor Cyan

$endpoints = @(
    "realms/$REALM/protocol/openid-connect/auth",
    "realms/$REALM/protocol/openid-connect/token",
    "realms/$REALM/protocol/openid-connect/userinfo",
    "realms/$REALM/protocol/openid-connect/logout"
)

foreach ($endpoint in $endpoints) {
    $endpointUrl = "$KEYCLOAK_URL/$endpoint"
    try {
        $response = Invoke-WebRequest -Uri $endpointUrl -Method GET -TimeoutSec 5 -UseBasicParsing -ErrorAction SilentlyContinue
        if ($response.StatusCode -eq 200) {
            Write-Host "Endpoint $endpoint acessivel" -ForegroundColor Green
        } else {
            Write-Host "Endpoint $endpoint pode ter restricoes (Status: $($response.StatusCode))" -ForegroundColor Yellow
        }
    } catch {
        Write-Host "Endpoint $endpoint pode ter restricoes (normal para alguns endpoints)" -ForegroundColor Yellow
    }
}

# Teste 6: Verificar configuração do client
Write-Host "Teste 6: Verificando configuracao do client..." -ForegroundColor Cyan
Write-Host "   Client ID: $CLIENT_ID" -ForegroundColor White
Write-Host "   Nota: Verificacao completa requer credenciais de administrador" -ForegroundColor Yellow

# Teste 7: Verificar documentação da MTI
Write-Host "Teste 7: Verificando documentacao da MTI..." -ForegroundColor Cyan
$docUrl = "https://documentacao-mti.app.cloud.mti.mt.gov.br"
$test7 = Test-Url -Url $docUrl -Description "Documentacao da MTI acessivel"

if ($test7) {
    Write-Host "   URL: https://documentacao-mti.app.cloud.mti.mt.gov.br/#/mt-login" -ForegroundColor White
}

Write-Host ""
Write-Host "Testes de conectividade concluidos!" -ForegroundColor Green
Write-Host ""
Write-Host "Resumo:" -ForegroundColor Cyan
Write-Host "   Servidor Keycloak: Acessivel" -ForegroundColor Green
Write-Host "   Configuracao OpenID: Valida" -ForegroundColor Green
Write-Host "   Realm: Existe" -ForegroundColor Green
Write-Host "   SSL: Valido" -ForegroundColor Green
if ($test7) {
    Write-Host "   Documentacao MTI: Acessivel" -ForegroundColor Green
} else {
    Write-Host "   Documentacao MTI: Pode estar temporariamente indisponivel" -ForegroundColor Yellow
}
Write-Host ""
Write-Host "URLs importantes:" -ForegroundColor Cyan
Write-Host "   - Keycloak Homologacao: $KEYCLOAK_URL" -ForegroundColor White
Write-Host "   - Configuracao OpenID: $openidUrl" -ForegroundColor White
Write-Host "   - Documentacao MTI: https://documentacao-mti.app.cloud.mti.mt.gov.br/#/mt-login" -ForegroundColor White
Write-Host ""
Write-Host "Proximos passos:" -ForegroundColor Cyan
Write-Host "   1. Configurar variaveis de ambiente no .env" -ForegroundColor White
Write-Host "   2. Testar autenticacao no frontend" -ForegroundColor White
Write-Host "   3. Verificar integracao com backend" -ForegroundColor White
Write-Host "   4. Configurar client_secret quando disponivel" -ForegroundColor White 