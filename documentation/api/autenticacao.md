# Autenticação da API - IA-MARKDOWN

## 🔐 Visão Geral da Autenticação

O IA-MARKDOWN utiliza Keycloak para autenticação e autorização, implementando padrões OAuth2/OpenID Connect para segurança enterprise-grade.

## 🏗️ Arquitetura de Autenticação

### Componentes
- **Keycloak**: Servidor de identidade e acesso
- **FastAPI**: Framework da API
- **JWT**: Tokens de autenticação
- **Redis**: Cache de sessões

### Fluxo de Autenticação
```mermaid
graph TD
    A[Cliente] --> B[Login Keycloak]
    B --> C[Token JWT]
    C --> D[API Request]
    D --> E[Token Validation]
    E --> F[Authorization Check]
    F --> G[API Response]
```

## 🔑 Configuração do Keycloak

### 1. Acesso ao Keycloak
```bash
# URL do Keycloak
http://localhost:8080

# Credenciais de administrador
Username: admin
Password: admin
```

### 2. Configuração do Realm

1. **Acesse o Keycloak** em `http://localhost:8080`
2. **Faça login** com admin/admin
3. **Crie um novo realm** chamado `ia-markdown`
4. **Configure as políticas** de segurança

### 3. Configuração do Client

#### Criar Client
1. **Vá para Clients** no realm
2. **Clique em Create**
3. **Configure o client**:
   - Client ID: `ia-markdown-client`
   - Client Protocol: `openid-connect`
   - Access Type: `confidential`

#### Configurar URLs
- **Valid Redirect URIs**: `http://localhost:8000/*`
- **Web Origins**: `http://localhost:8000`
- **Admin URL**: `http://localhost:8000`

#### Obter Client Secret
1. **Vá em Credentials**
2. **Copie o Secret**
3. **Adicione ao .env**:
```bash
KEYCLOAK_CLIENT_SECRET=seu_client_secret_aqui
```

### 4. Configuração de Usuários

#### Criar Usuário
1. **Vá para Users**
2. **Clique em Add User**
3. **Configure**:
   - Username: `test_user`
   - Email: `test@example.com`
   - Email Verified: `ON`
   - Required Actions: `Configure OTP`

#### Definir Senha
1. **Vá em Credentials**
2. **Defina a senha**: `test123`
3. **Temporary**: `OFF`

#### Configurar Roles
1. **Vá em Role Mappings**
2. **Adicione roles** conforme necessário:
   - `user`: Acesso básico
   - `admin`: Acesso administrativo

## 🔧 Configuração da API

### Variáveis de Ambiente
```bash
# Keycloak Configuration
KEYCLOAK_URL=http://localhost:8080
KEYCLOAK_REALM=ia-markdown
KEYCLOAK_CLIENT_ID=ia-markdown-client
KEYCLOAK_CLIENT_SECRET=seu_client_secret_aqui
KEYCLOAK_AUDIENCE=ia-markdown-api

# JWT Configuration
ACCESS_TOKEN_SECRET_KEY=sua_chave_secreta_muito_segura
REFRESH_TOKEN_SECRET_KEY=sua_chave_refresh_muito_segura
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_MINUTES=1440
```

### Configuração FastAPI
```python
# src/api/security.py
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from keycloak import KeycloakOpenID

# Configuração Keycloak
keycloak_openid = KeycloakOpenID(
    server_url=settings.KEYCLOAK_URL,
    client_id=settings.KEYCLOAK_CLIENT_ID,
    client_secret_key=settings.KEYCLOAK_CLIENT_SECRET,
    realm_name=settings.KEYCLOAK_REALM,
    verify=True
)

# Dependência de autenticação
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    try:
        token = credentials.credentials
        user_info = keycloak_openid.decode_token(
            token,
            key=keycloak_openid.public_key(),
            options={
                "verify_signature": True,
                "verify_aud": True,
                "verify_exp": True
            }
        )
        return user_info
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido"
        )
```

## 🔄 Fluxo de Autenticação

### 1. Login do Usuário

#### Obter Token de Acesso
```bash
# Endpoint de login
POST http://localhost:8080/auth/realms/ia-markdown/protocol/openid-connect/token

# Body
grant_type=password&
client_id=ia-markdown-client&
client_secret=seu_client_secret&
username=test_user&
password=test123
```

#### Resposta
```json
{
  "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 300,
  "refresh_expires_in": 1800,
  "token_type": "Bearer"
}
```

### 2. Usar Token na API

#### Headers
```http
Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

#### Exemplo de Request
```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Authorization: Bearer <seu_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Teste de autenticação",
    "pipeline": "default"
  }'
```

## 🔒 Autorização e Roles

### Roles Disponíveis

#### User Role
- **Acesso**: Endpoints básicos
- **Permissões**:
  - `/chat` - Chat com IA
  - `/contexts` - Gerenciar contextos
  - `/documents` - Upload de documentos
  - `/users/me` - Informações do usuário

#### Admin Role
- **Acesso**: Todos os endpoints
- **Permissões adicionais**:
  - `/users` - Gerenciar usuários
  - `/system/*` - Informações do sistema
  - `/pipelines` - Gerenciar pipelines
  - `/retrievers` - Gerenciar retrievers

### Verificação de Roles
```python
# src/api/security.py
def require_role(required_role: str):
    def role_checker(current_user: dict = Depends(get_current_user)):
        if required_role not in current_user.get("realm_access", {}).get("roles", []):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Acesso negado"
            )
        return current_user
    return role_checker

# Uso nos endpoints
@router.get("/admin/users")
async def get_users(current_user: dict = Depends(require_role("admin"))):
    return {"users": []}
```

## 🔄 Refresh Token

### Renovar Token
```bash
# Endpoint de refresh
POST http://localhost:8080/auth/realms/ia-markdown/protocol/openid-connect/token

# Body
grant_type=refresh_token&
client_id=ia-markdown-client&
client_secret=seu_client_secret&
refresh_token=seu_refresh_token
```

### Resposta
```json
{
  "access_token": "novo_access_token",
  "refresh_token": "novo_refresh_token",
  "expires_in": 300,
  "refresh_expires_in": 1800
}
```

## 🛡️ Segurança

### Validação de Token
- **Assinatura**: Verificação da assinatura JWT
- **Expiração**: Verificação de expiração
- **Audience**: Verificação do audience
- **Issuer**: Verificação do issuer

### Rate Limiting
- **Por usuário**: Baseado no token JWT
- **Por IP**: Proteção adicional
- **Configurável**: Limites ajustáveis

### Logs de Auditoria
```json
{
  "timestamp": "2024-01-01T00:00:00Z",
  "user_id": "user123",
  "action": "login",
  "ip_address": "192.168.1.100",
  "user_agent": "Mozilla/5.0...",
  "success": true
}
```

## 🔍 Troubleshooting

### Problema: Token Inválido
```bash
# Verificar token
curl -X GET "http://localhost:8000/health" \
  -H "Authorization: Bearer <token>"

# Resposta esperada
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### Problema: Acesso Negado
```bash
# Verificar roles do usuário
# Acesse Keycloak > Users > Seu usuário > Role Mappings
# Adicione as roles necessárias
```

### Problema: Keycloak não conecta
```bash
# Verificar se Keycloak está rodando
docker ps | grep keycloak

# Verificar logs
cd docker && docker-compose -f docker-compose.dev.yml logs keycloak
```

## 📝 Exemplos Práticos

### 1. Login Completo
```python
import requests

# 1. Obter token
login_data = {
    "grant_type": "password",
    "client_id": "ia-markdown-client",
    "client_secret": "seu_client_secret",
    "username": "test_user",
    "password": "test123"
}

response = requests.post(
    "http://localhost:8080/auth/realms/ia-markdown/protocol/openid-connect/token",
    data=login_data
)

token_data = response.json()
access_token = token_data["access_token"]

# 2. Usar token na API
headers = {
    "Authorization": f"Bearer {access_token}",
    "Content-Type": "application/json"
}

chat_response = requests.post(
    "http://localhost:8000/chat",
    headers=headers,
    json={"message": "Teste de autenticação"}
)

print(chat_response.json())
```

### 2. Refresh Token
```python
# Renovar token
refresh_data = {
    "grant_type": "refresh_token",
    "client_id": "ia-markdown-client",
    "client_secret": "seu_client_secret",
    "refresh_token": token_data["refresh_token"]
}

refresh_response = requests.post(
    "http://localhost:8080/auth/realms/ia-markdown/protocol/openid-connect/token",
    data=refresh_data
)

new_token_data = refresh_response.json()
new_access_token = new_token_data["access_token"]
```

## ✅ Checklist de Configuração

- [ ] Keycloak rodando em `http://localhost:8080`
- [ ] Realm `ia-markdown` criado
- [ ] Client `ia-markdown-client` configurado
- [ ] Client secret obtido e configurado
- [ ] Usuário de teste criado
- [ ] Roles configurados
- [ ] Variáveis de ambiente configuradas
- [ ] Token de acesso obtido
- [ ] API respondendo com autenticação

---

Esta documentação fornece uma guia completa para configurar e usar a autenticação do IA-MARKDOWN com Keycloak. 