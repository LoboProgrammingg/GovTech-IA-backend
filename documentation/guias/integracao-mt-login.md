# Integração com MT Login

## Visão Geral

Este documento descreve como o sistema IA-MARKDOWN foi configurado para integração com o **MT Login**, a plataforma de autenticação unificada do Governo do Estado de Mato Grosso.

## O que é o MT Login?

O MT Login é um projeto de autenticação unificada dos serviços digitais do Governo do Estado de Mato Grosso, desenvolvido e mantido pela MTI (Secretaria de Estado de Tecnologia da Informação). Ele permite aos cidadãos utilizar uma única credencial para acessar diversos serviços públicos digitais.

### Características Principais

- **Autenticação Unificada**: Uma única credencial para múltiplos serviços
- **Baseado em Keycloak**: Utiliza o Keycloak como ferramenta de autenticação e autorização
- **Padrão OAuth2.0**: Integração via protocolo OAuth2.0/OpenID Connect
- **Dados Pessoais**: Acesso a informações como CPF, nome, email, etc.

## Configuração do Ambiente

### Ambientes Disponíveis

| Ambiente | URL | Status |
|----------|-----|--------|
| **DEV** | `https://dev.login.mt.gov.br` | Desenvolvimento |
| **HOMOL** | `https://hml.login.mt.gov.br` | Homologação |
| **PROD** | `https://login.mt.gov.br` | Produção |

### Configurações por Ambiente

#### Ambiente de Homologação (Atual)

```bash
# Backend (.env)
KEYCLOAK_URL=https://hml.login.mt.gov.br/auth
KEYCLOAK_REALM=mt-realm
KEYCLOAK_CLIENT_ID=projeto-template-integracao
KEYCLOAK_CLIENT_SECRET=projeto-secret
KEYCLOAK_AUDIENCE=projeto-template-integracao

# Frontend (variáveis de ambiente)
VITE_KEYCLOAK_URL=https://hml.login.mt.gov.br/auth
VITE_KEYCLOAK_REALM=mt-realm
VITE_KEYCLOAK_CLIENT_ID=projeto-template-integracao
```

#### Ambiente de Produção (Futuro)

```bash
# Backend (.env)
KEYCLOAK_URL=https://login.mt.gov.br/auth
KEYCLOAK_REALM=mt-realm
KEYCLOAK_CLIENT_ID=sistema-mti-govtech-ia-prod
KEYCLOAK_CLIENT_SECRET=your_production_client_secret_here
KEYCLOAK_AUDIENCE=sistema-mti-govtech-ia-prod

# Frontend (variáveis de ambiente)
VITE_KEYCLOAK_URL=https://login.mt.gov.br/auth
VITE_KEYCLOAK_REALM=mt-realm
VITE_KEYCLOAK_CLIENT_ID=sistema-mti-govtech-ia-prod
```

## Fluxo de Autenticação

### 1. Login com Redirecionamento (Recomendado)

```mermaid
sequenceDiagram
    participant U as Usuário
    participant F as Frontend
    participant M as MT Login
    participant B as Backend

    U->>F: Acessa aplicação
    F->>M: Redireciona para login
    U->>M: Insere credenciais
    M->>F: Retorna com código
    F->>M: Troca código por token
    M->>F: Retorna access_token
    F->>B: Requisições com Bearer token
    B->>F: Resposta autenticada
```

### 2. Login Programático (API)

```mermaid
sequenceDiagram
    participant U as Usuário
    participant F as Frontend
    participant M as MT Login

    U->>F: Insere credenciais
    F->>M: POST /token (grant_type=password)
    M->>F: Retorna access_token
    F->>F: Armazena token
```

## Implementação Técnica

### Backend (FastAPI)

#### Configuração do Keycloak

```python
# src/core/keycloak.py
@lru_cache(maxsize=1)
def get_keycloak_openid():
    """Retorna uma instância do KeycloakOpenID configurada para MT Login."""
    settings = get_settings()
    keycloak_openid = KeycloakOpenID(
        server_url=settings.keycloak_url,
        client_id=settings.keycloak_client_id,
        realm_name=settings.keycloak_realm,
        client_secret_key=settings.keycloak_client_secret,
        verify=settings.keycloak_verify_ssl,
    )
    return keycloak_openid
```

#### Validação de Token

```python
def verify_jwt_token(token: str) -> Dict[str, Any]:
    """Verifica e decodifica o token JWT do MT Login."""
    settings = get_settings()
    public_key = get_public_key(token)
    payload = jwt.decode(
        token,
        public_key,
        algorithms=["RS256"],
        options={"verify_exp": True, "verify_aud": False},
    )
    return payload
```

#### Dependency para Autenticação

```python
def get_current_user(request: Request) -> Dict[str, Any]:
    """Obtém o usuário atual autenticado via MT Login."""
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token JWT do MT Login não fornecido.")
    
    token = auth_header.split()[1]
    return verify_jwt_token(token)
```

### Frontend (React + TypeScript)

#### Configuração do Keycloak

```typescript
// frontend/src/lib/keycloak.ts
const keycloakConfig = {
  url: import.meta.env.VITE_KEYCLOAK_URL || 'https://hml.login.mt.gov.br/auth',
  realm: import.meta.env.VITE_KEYCLOAK_REALM || 'mt-realm',
  clientId: import.meta.env.VITE_KEYCLOAK_CLIENT_ID || 'projeto-template-integracao',
};

const keycloak = new Keycloak(keycloakConfig);
```

#### Inicialização

```typescript
export const initKeycloak = async (): Promise<boolean> => {
  const authenticated = await keycloak.init({
    onLoad: 'check-sso',
    silentCheckSsoRedirectUri: window.location.origin + '/silent-check-sso.html',
    pkceMethod: 'S256',
    checkLoginIframe: false,
    redirectUri: window.location.origin + '/',
    enableLogging: true,
    scope: 'openid email profile',
    flow: 'standard',
    responseMode: 'fragment',
    silentCheckSsoFallback: false,
  });
  return authenticated;
};
```

#### Login Programático

```typescript
export const login = async (username?: string, password?: string): Promise<void> => {
  if (username && password) {
    const response = await fetch(`${keycloakConfig.url}/realms/${keycloakConfig.realm}/protocol/openid-connect/token`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: new URLSearchParams({
        grant_type: 'password',
        client_id: keycloakConfig.clientId,
        username: username,
        password: password,
      }),
    });
    
    const tokenData = await response.json();
    keycloak.token = tokenData.access_token;
    // ... processar token
  }
};
```

## Dados do Usuário

### Informações Disponíveis

O MT Login fornece as seguintes informações do usuário:

```json
{
  "sub": "91e7557c-c8e8-4831-b2c2-eb967a087ed1",
  "email_verified": false,
  "realm_access": {
    "roles": [
      "offline_access",
      "uma_authorization",
      "default-roles-mt-realm"
    ]
  },
  "cpf": "47779229602",
  "name": "Lucas Bryan Figueiredo",
  "preferred_username": "47779229602",
  "given_name": "Lucas",
  "dataNascimento": "09/03/1965",
  "family_name": "Rafael Gael Lorenzo Figueiredo",
  "email": "lucas-figueiredo78@gmx.net",
  "nomeMae": "Melissa Luciana"
}
```

### Mapeamento de Dados

```typescript
const userInfo = {
  id: keycloak.tokenParsed.sub,
  email: keycloak.tokenParsed.email,
  full_name: keycloak.tokenParsed.name,
  cpf: keycloak.tokenParsed.cpf,
  roles: keycloak.tokenParsed.realm_access?.roles || [],
  is_active: true,
  organization: 'MTI',
  department: keycloak.tokenParsed.department || 'N/A',
  employee_id: keycloak.tokenParsed.employee_id || 'N/A',
};
```

## Segurança

### Validação de Token

- **Algoritmo**: RS256 (RSA + SHA256)
- **Verificação de Expiração**: Habilitada
- **Verificação de Audience**: Desabilitada (configurável)
- **JWKS**: Obtido automaticamente do MT Login

### Configurações de SSL

```python
# Para ambiente de homologação
keycloak_verify_ssl: bool = True
keycloak_ssl_required: str = "external"

# Para ambiente de produção
keycloak_verify_ssl: bool = True
keycloak_ssl_required: str = "all"
```

## Troubleshooting

### Problemas Comuns

#### 1. Token Inválido

**Sintoma**: `Token JWT do MT Login inválido`

**Solução**:
- Verificar se o token não expirou
- Confirmar se o client_id está correto
- Validar se a URL do Keycloak está correta

#### 2. CORS Errors

**Sintoma**: `CORS policy: No 'Access-Control-Allow-Origin' header`

**Solução**:
- Configurar `CORS_ALLOWED_ORIGINS` corretamente
- Verificar se a URL de origem está na lista de permitidos

#### 3. Client ID Não Encontrado

**Sintoma**: `Client not found`

**Solução**:
- Confirmar se o client_id foi criado no Keycloak
- Verificar se está no realm correto (`mt-realm`)
- Aguardar criação do client específico pela SEPLAG

### Logs de Debug

Para habilitar logs detalhados:

```bash
# Backend
LOG_LEVEL=DEBUG

# Frontend
enableLogging: true
```

## Próximos Passos

### 1. Solicitação de Client ID Específico

Para obter um client_id específico para a aplicação:

1. **Contatar SEPLAG**: Solicitar criação do client
2. **Fornecer Informações**:
   - Nome da aplicação: `IA-MARKDOWN`
   - URLs de redirecionamento
   - Escopo necessário
3. **Aguardar Aprovação**: Processo pode levar alguns dias

### 2. Migração para Produção

Quando o client_id de produção for criado:

1. **Atualizar Configurações**:
   - Alterar URLs para produção
   - Configurar client_id específico
   - Ajustar CORS origins
2. **Testes de Integração**:
   - Validar fluxo completo
   - Testar com usuários reais
   - Verificar logs de auditoria

### 3. Monitoramento

Implementar monitoramento específico:

- Logs de autenticação
- Métricas de sucesso/falha
- Alertas para problemas de conectividade
- Auditoria de acessos

## Referências

- [Documentação MT Login](https://documentacao-mti.app.cloud.mti.mt.gov.br/#/mt-login)
- [Keycloak Documentation](https://www.keycloak.org/documentation)
- [OpenID Connect Specification](https://openid.net/specs/openid-connect-core-1_0.html)
- [OAuth 2.0 Specification](https://tools.ietf.org/html/rfc6749)

## Suporte

Para suporte técnico relacionado ao MT Login:

- **Email**: suporte.mtlogin@mti.mt.gov.br
- **Documentação**: https://documentacao-mti.app.cloud.mti.mt.gov.br
- **SEPLAG**: Para solicitação de client_id específico 