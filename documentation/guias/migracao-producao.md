# Guia de Migração para Produção - IA-MARKDOWN

## 📋 Visão Geral

Este guia detalha todos os passos necessários para migrar o sistema IA-MARKDOWN do ambiente de homologação para produção, incluindo configurações de segurança, URLs, credenciais e otimizações.

---

## 🎯 Pré-requisitos

### 1. **Client ID de Produção**
- ✅ Solicitar à SEPLAG o `client_id` específico para produção
- ✅ Obter `client_secret` de produção
- ✅ Configurar URLs de redirecionamento permitidas

### 2. **Infraestrutura**
- ✅ Servidor de produção configurado
- ✅ Domínio configurado (ex: `govtech-ia.mti.mt.gov.br`)
- ✅ Certificados SSL válidos
- ✅ Banco de dados PostgreSQL com pgvector

### 3. **Credenciais de Produção**
- ✅ API Keys de produção (Gemini, Serper, etc.)
- ✅ Chaves secretas de produção
- ✅ Credenciais de banco de dados

---

## 🔧 Arquivos que Precisam ser Alterados

### 1. **Arquivo de Configuração Principal**

#### `env.production.example` → `.env`

```bash
# Copiar arquivo de exemplo
cp env.production.example .env
```

**Alterações necessárias:**

```bash
# Configurações de Produção - MTI
ACCESS_TOKEN_SECRET_KEY=your_production_access_token_secret_key_here
REFRESH_TOKEN_SECRET_KEY=your_production_refresh_token_secret_key_here
SECRET_KEY=production-secret-key-change-in-production

# Configurações Keycloak MTI - Ambiente de Produção
KEYCLOAK_URL=https://login.mt.gov.br/auth
KEYCLOAK_REALM=mt-realm
KEYCLOAK_CLIENT_ID=sistema-mti-govtech-ia-prod  # ← CLIENT ID DE PRODUÇÃO
KEYCLOAK_CLIENT_SECRET=your_production_client_secret_here
KEYCLOAK_AUDIENCE=sistema-mti-govtech-ia-prod

# Configurações CORS para ambiente de produção MTI
CORS_ALLOWED_ORIGINS=https://govtech-ia.mti.mt.gov.br,https://documentacao-mti.app.cloud.mti.mt.gov.br

# Configurações Frontend - Ambiente de Produção MTI
VITE_KEYCLOAK_URL=https://login.mt.gov.br/auth
VITE_KEYCLOAK_REALM=mt-realm
VITE_KEYCLOAK_CLIENT_ID=sistema-mti-govtech-ia-prod
VITE_API_URL=https://api-govtech-ia.mti.mt.gov.br

# Configurações de Segurança para Produção
SSL_REQUIRED=all
VERIFY_SSL=true

# Configurações de Monitoramento
DEBUG=false
LOG_LEVEL=INFO
ENVIRONMENT=production
```

### 2. **Configurações Docker**

#### `docker/backend/docker-compose.yml`

```yaml
# Alterar configurações de produção
services:
  api:
    environment:
      - ENVIRONMENT=production
      - DEBUG=false
      - LOG_LEVEL=INFO
    # Remover volumes de desenvolvimento
    # volumes:
    #   - ../../src:/app/src:ro
    #   - ../../docs:/app/docs:ro
    command: ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4", "--log-level", "info"]
```

#### `docker/frontend/docker-compose.yml`

```yaml
# Alterar configurações de produção
services:
  frontend:
    environment:
      - NODE_ENV=production
    # Remover volumes de desenvolvimento
    # volumes:
    #   - ../../frontend/src:/app/src:ro
    command: ["npm", "run", "build"]
```

### 3. **Configurações de Segurança**

#### `src/core/config.py`

```python
# Verificar se as validações estão corretas para produção
@field_validator("environment")
@classmethod
def validate_environment(cls, v: str) -> str:
    allowed = ["development", "homologation", "staging", "production", "test"]
    if v not in allowed:
        raise ValueError(f"Environment must be one of {allowed}")
    return v

@field_validator("keycloak_url")
@classmethod
def validate_keycloak_url(cls, v: str) -> str:
    """Valida se a URL do Keycloak está correta para o ambiente MT Login"""
    if not v.startswith(("https://dev.login.mt.gov.br", "https://hml.login.mt.gov.br", "https://login.mt.gov.br")):
        logger.warning(f"⚠️ URL do Keycloak pode não estar correta: {v}")
    return v
```

### 4. **Configurações Frontend**

#### `frontend/src/lib/keycloak.ts`

```typescript
// Verificar se está usando as variáveis de ambiente corretas
const keycloakConfig = {
  url: import.meta.env.VITE_KEYCLOAK_URL || 'https://login.mt.gov.br/auth',
  realm: import.meta.env.VITE_KEYCLOAK_REALM || 'mt-realm',
  clientId: import.meta.env.VITE_KEYCLOAK_CLIENT_ID || 'sistema-mti-govtech-ia-prod',
};
```

---

## 🚀 Scripts de Migração

### 1. **Script de Validação de Produção**

Criar `scripts/validate-production.py`:

```python
#!/usr/bin/env python3
"""
Script para validar configurações de produção
"""
import os
import sys
import httpx
from pathlib import Path

def validate_production_config():
    """Valida configurações específicas de produção"""
    print("🔍 Validando configurações de produção...")
    
    # Verificar variáveis críticas
    critical_vars = [
        "ENVIRONMENT",
        "KEYCLOAK_URL", 
        "KEYCLOAK_CLIENT_ID",
        "KEYCLOAK_CLIENT_SECRET",
        "CORS_ALLOWED_ORIGINS"
    ]
    
    for var in critical_vars:
        value = os.getenv(var)
        if not value:
            print(f"❌ Variável crítica ausente: {var}")
            return False
        print(f"✅ {var}: {value[:20]}..." if len(value) > 20 else f"✅ {var}: {value}")
    
    # Verificar se está em produção
    if os.getenv("ENVIRONMENT") != "production":
        print("❌ ENVIRONMENT não está configurado como 'production'")
        return False
    
    # Verificar URLs de produção
    keycloak_url = os.getenv("KEYCLOAK_URL")
    if not keycloak_url.startswith("https://login.mt.gov.br"):
        print("❌ KEYCLOAK_URL não é de produção")
        return False
    
    print("✅ Configurações de produção validadas")
    return True

if __name__ == "__main__":
    success = validate_production_config()
    sys.exit(0 if success else 1)
```

### 2. **Script de Backup**

Criar `scripts/backup-production.py`:

```python
#!/usr/bin/env python3
"""
Script para backup antes da migração
"""
import os
import shutil
from datetime import datetime
from pathlib import Path

def backup_configs():
    """Faz backup das configurações atuais"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = Path(f"backup_{timestamp}")
    backup_dir.mkdir(exist_ok=True)
    
    # Arquivos para backup
    files_to_backup = [
        ".env",
        "docker/backend/docker-compose.yml",
        "docker/frontend/docker-compose.yml",
        "src/core/config.py"
    ]
    
    for file_path in files_to_backup:
        if Path(file_path).exists():
            shutil.copy2(file_path, backup_dir / Path(file_path).name)
            print(f"✅ Backup: {file_path}")
    
    print(f"✅ Backup criado em: {backup_dir}")

if __name__ == "__main__":
    backup_configs()
```

---

## 🔒 Configurações de Segurança

### 1. **Variáveis de Ambiente Críticas**

```bash
# Gerar chaves secretas fortes
ACCESS_TOKEN_SECRET_KEY=$(openssl rand -hex 32)
REFRESH_TOKEN_SECRET_KEY=$(openssl rand -hex 32)
SECRET_KEY=$(openssl rand -hex 32)

# Configurações de SSL
SSL_REQUIRED=all
VERIFY_SSL=true
```

### 2. **Configurações de Log**

```bash
# Logs de produção
LOG_LEVEL=INFO
DEBUG=false
ENVIRONMENT=production

# Monitoramento
METRICS_ENABLED=true
HEALTH_CHECK_ENABLED=true
```

### 3. **Configurações de Performance**

```bash
# Cache
CACHE_ENABLED=true
CACHE_TTL=3600
CACHE_MAX_SIZE=1000

# Workers
UVICORN_WORKERS=4
```

---

## 📋 Checklist de Migração

### **Fase 1: Preparação**
- [ ] Solicitar client_id de produção à SEPLAG
- [ ] Obter credenciais de produção
- [ ] Configurar domínio e SSL
- [ ] Preparar servidor de produção

### **Fase 2: Configuração**
- [ ] Copiar `env.production.example` para `.env`
- [ ] Atualizar todas as variáveis de produção
- [ ] Configurar URLs de redirecionamento no MT Login
- [ ] Atualizar configurações Docker

### **Fase 3: Validação**
- [ ] Executar `python scripts/validate-production.py`
- [ ] Testar conectividade com MT Login
- [ ] Validar CORS e SSL
- [ ] Testar fluxo de autenticação

### **Fase 4: Deploy**
- [ ] Fazer backup das configurações atuais
- [ ] Deploy do backend
- [ ] Deploy do frontend
- [ ] Configurar monitoramento

### **Fase 5: Verificação**
- [ ] Testar login com usuários reais
- [ ] Verificar logs de produção
- [ ] Validar performance
- [ ] Configurar alertas

---

## 🚨 Pontos de Atenção

### 1. **Segurança**
- ✅ Nunca commitar arquivos `.env` com credenciais
- ✅ Usar chaves secretas fortes
- ✅ Configurar SSL obrigatório
- ✅ Validar CORS adequadamente

### 2. **Performance**
- ✅ Configurar workers adequados
- ✅ Habilitar cache
- ✅ Otimizar builds de produção
- ✅ Configurar CDN se necessário

### 3. **Monitoramento**
- ✅ Configurar logs estruturados
- ✅ Implementar health checks
- ✅ Configurar alertas
- ✅ Monitorar performance

### 4. **Backup**
- ✅ Fazer backup antes da migração
- ✅ Configurar backup automático
- ✅ Testar restauração
- ✅ Documentar procedimentos

---

## 📞 Suporte

### **Contatos Importantes**
- **SEPLAG**: Para solicitação de client_id de produção
- **MTI Infraestrutura**: Para configuração de domínio e SSL
- **Equipe de Desenvolvimento**: Para suporte técnico

### **Documentação Adicional**
- [Guia de Integração MT Login](./integracao-mt-login.md)
- [Documentação da API](../api/documentacao.md)
- [Troubleshooting](../referencia/troubleshooting.md)

---

## 🔄 Rollback

Em caso de problemas, para fazer rollback:

1. **Restaurar backup**:
   ```bash
   # Restaurar configurações
   cp backup_YYYYMMDD_HHMMSS/.env .env
   cp backup_YYYYMMDD_HHMMSS/docker-compose.yml docker/backend/
   ```

2. **Reiniciar serviços**:
   ```bash
   docker-compose -f docker/backend/docker-compose.yml down
   docker-compose -f docker/frontend/docker-compose.yml down
   docker-compose -f docker/backend/docker-compose.yml up -d
   docker-compose -f docker/frontend/docker-compose.yml up -d
   ```

3. **Verificar funcionamento**:
   ```bash
   python scripts/validate-mt-login-basic.py
   ```

---

**🎯 Lembre-se**: A migração para produção é um processo crítico. Sempre teste em ambiente de staging antes de ir para produção! 