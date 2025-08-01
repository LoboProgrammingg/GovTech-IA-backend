# Controle de Sites - IA-MARKDOWN

## 🌐 Visão Geral do Controle de Sites

O sistema de controle de sites do IA-MARKDOWN permite gerenciar e monitorar o acesso a diferentes fontes de informação web, garantindo segurança e conformidade.

## 🏗️ Arquitetura do Sistema

### Componentes Principais
- **Web Search Tool**: Ferramenta de busca na web
- **Site Validator**: Validador de URLs
- **Access Control**: Controle de acesso
- **Rate Limiting**: Limitação de requisições
- **Logging**: Logs de auditoria

### Fluxo de Processamento
```mermaid
graph TD
    A[Request] --> B[Site Validator]
    B --> C{Site Permitido?}
    C -->|Sim| D[Rate Limiting]
    C -->|Não| E[Blocked]
    D --> F[Web Search]
    F --> G[Response]
    E --> H[Error Response]
```

## 🔧 Configuração

### Variáveis de Ambiente
```bash
# Controle de Sites
ALLOWED_SITES=https://example.com,https://trusted-site.com
BLOCKED_SITES=https://blocked-site.com
MAX_REQUESTS_PER_MINUTE=100
MAX_REQUESTS_PER_HOUR=1000
```

### Configuração de Sites Permitidos
```python
# src/ai/tools/config.py
ALLOWED_SITES = [
    "https://www.gov.br",
    "https://www.mti.gov.br",
    "https://www.ibge.gov.br",
    "https://www.bcb.gov.br"
]

BLOCKED_SITES = [
    "https://malicious-site.com",
    "https://blocked-domain.com"
]
```

## 🛡️ Segurança

### Validação de URLs
```python
def validate_url(url: str) -> bool:
    """Valida se a URL está na lista de sites permitidos."""
    parsed_url = urlparse(url)
    domain = parsed_url.netloc
    
    # Verificar se está na lista de bloqueados
    if domain in BLOCKED_SITES:
        return False
    
    # Verificar se está na lista de permitidos
    if domain in ALLOWED_SITES:
        return True
    
    return False
```

### Rate Limiting por Site
```python
def check_rate_limit(site: str, user_id: str) -> bool:
    """Verifica se o usuário não excedeu o limite de requisições."""
    key = f"rate_limit:{user_id}:{site}"
    current_requests = redis_client.get(key)
    
    if current_requests and int(current_requests) >= MAX_REQUESTS_PER_MINUTE:
        return False
    
    redis_client.incr(key)
    redis_client.expire(key, 60)  # 1 minuto
    return True
```

## 📊 Monitoramento

### Logs de Auditoria
```json
{
  "timestamp": "2024-01-01T00:00:00Z",
  "user_id": "user123",
  "action": "web_search",
  "site": "https://www.gov.br",
  "query": "estrutura organizacional",
  "status": "success",
  "response_time": 1.2
}
```

### Métricas Disponíveis
- **Requests por site**: Número de requisições por domínio
- **Blocked requests**: Requisições bloqueadas
- **Response times**: Tempos de resposta por site
- **Error rates**: Taxa de erro por site

## 🔍 Troubleshooting

### Problema: Site Bloqueado
```bash
# Verificar se o site está na lista de bloqueados
poetry run python -c "
from src.ai.tools.config import BLOCKED_SITES
print('Sites bloqueados:', BLOCKED_SITES)
"
```

### Problema: Rate Limit Excedido
```bash
# Verificar rate limit atual
redis-cli -a redis_password get "rate_limit:user123:https://www.gov.br"
```

### Problema: Site não Permitido
```bash
# Adicionar site à lista de permitidos
# Editar src/ai/tools/config.py
ALLOWED_SITES.append("https://novo-site.com")
```

## 📝 Exemplos de Uso

### Busca Web com Controle
```python
from src.ai.tools.web_search import WebSearchTool

# Inicializar ferramenta
web_search = WebSearchTool()

# Busca com validação
try:
    results = await web_search.search(
        "estrutura organizacional MTI",
        validate_sites=True
    )
    print("Resultados:", results)
except SiteBlockedError:
    print("Site bloqueado")
except RateLimitExceededError:
    print("Rate limit excedido")
```

### Configuração Dinâmica
```python
# Adicionar site dinamicamente
from src.ai.tools.config import add_allowed_site

add_allowed_site("https://novo-site-trustworthy.com")

# Remover site
from src.ai.tools.config import remove_allowed_site

remove_allowed_site("https://site-removido.com")
```

## 🔧 Configuração Avançada

### Whitelist por Usuário
```python
def get_user_allowed_sites(user_id: str) -> List[str]:
    """Obtém sites permitidos específicos do usuário."""
    user_sites = redis_client.get(f"user_sites:{user_id}")
    if user_sites:
        return json.loads(user_sites)
    return ALLOWED_SITES
```

### Blacklist Dinâmica
```python
def add_blocked_site(site: str, reason: str = ""):
    """Adiciona site à blacklist."""
    BLOCKED_SITES.append(site)
    log_blocked_site(site, reason)
```

## 📈 Relatórios

### Relatório de Uso
```python
def generate_usage_report(start_date: str, end_date: str):
    """Gera relatório de uso dos sites."""
    return {
        "period": f"{start_date} to {end_date}",
        "total_requests": 1500,
        "sites_accessed": [
            {
                "site": "https://www.gov.br",
                "requests": 500,
                "success_rate": 0.98
            }
        ],
        "blocked_requests": 25,
        "rate_limit_exceeded": 10
    }
```

## 🔒 Conformidade

### Políticas de Segurança
- **Whitelist**: Apenas sites previamente aprovados
- **Rate Limiting**: Controle de requisições por usuário
- **Logging**: Logs completos para auditoria
- **Monitoring**: Monitoramento em tempo real

### Conformidade Regulatória
- **LGPD**: Proteção de dados pessoais
- **Governança**: Controle de acesso a informações
- **Auditoria**: Rastreabilidade completa
- **Segurança**: Proteção contra ameaças

## 🚀 Melhorias Futuras

### Funcionalidades Planejadas
1. **Machine Learning**: Detecção automática de sites maliciosos
2. **Geolocalização**: Controle baseado em localização
3. **Categorização**: Categorização automática de sites
4. **Alertas**: Alertas em tempo real para violações
5. **Dashboard**: Interface web para gerenciamento

### Integrações
- **SIEM**: Integração com sistemas de segurança
- **LDAP**: Integração com diretórios corporativos
- **API**: APIs para gerenciamento externo
- **Webhooks**: Notificações em tempo real

---

Este sistema de controle de sites garante que o IA-MARKDOWN acesse apenas fontes confiáveis e seguras, mantendo a conformidade com políticas de segurança corporativas. 