# Troubleshooting - IA-MARKDOWN

## 🔍 Visão Geral do Troubleshooting

Este guia fornece soluções para problemas comuns encontrados durante o desenvolvimento e operação do IA-MARKDOWN.

## 🚨 Problemas Críticos

### 1. Aplicação não inicia

#### Sintomas
```bash
# Erro ao iniciar servidor
Error: No module named 'src'
ModuleNotFoundError: No module named 'fastapi'
```

#### Soluções
```bash
# 1. Verificar se Poetry está instalado
poetry --version

# 2. Instalar dependências
poetry install

# 3. Ativar ambiente virtual
poetry shell

# 4. Verificar se módulos estão disponíveis
poetry run python -c "import fastapi; print('FastAPI OK')"
poetry run python -c "import src; print('src OK')"
```

#### Verificação de Ambiente
```bash
# Verificar Python
python --version  # Deve ser 3.10+

# Verificar Poetry
poetry --version

# Verificar dependências instaladas
poetry show

# Verificar ambiente virtual
poetry env info
```

### 2. Banco de dados não conecta

#### Sintomas
```bash
# Erro de conexão
OperationalError: (psycopg2.OperationalError) connection to server at "localhost" (127.0.0.1), port 5433 failed
```

#### Soluções
```bash
# 1. Verificar se PostgreSQL está rodando
docker ps | grep postgres

# 2. Verificar logs do PostgreSQL
cd docker && docker-compose -f docker-compose.dev.yml logs db

# 3. Reiniciar PostgreSQL
cd docker && docker-compose -f docker-compose.dev.yml restart db

# 4. Verificar conectividade
docker exec -it postgres_db_ia_dev pg_isready -U api_user -d ia_vector_db
```

#### Verificação de Configuração
```bash
# Verificar variáveis de ambiente
echo $DATABASE_URL

# Testar conexão manual
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db -c "SELECT 1;"

# Verificar extensão pgvector
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db -c "SELECT * FROM pg_extension WHERE extname = 'vector';"
```

### 3. Keycloak não funciona

#### Sintomas
```bash
# Erro de autenticação
HTTPException: 401 Unauthorized
JWTError: Invalid token
```

#### Soluções
```bash
# 1. Verificar se Keycloak está rodando
docker ps | grep keycloak

# 2. Verificar logs do Keycloak
cd docker && docker-compose -f docker-compose.dev.yml logs keycloak

# 3. Acessar interface web
# http://localhost:8080

# 4. Verificar configuração do client
# Acessar Keycloak > Clients > ia-markdown-client
```

#### Configuração do Keycloak
```bash
# 1. Criar realm
# Acessar http://localhost:8080
# Login: admin/admin
# Criar realm: ia-markdown

# 2. Criar client
# Client ID: ia-markdown-client
# Protocol: openid-connect
# Access Type: confidential

# 3. Configurar URLs
# Valid Redirect URIs: http://localhost:8000/*
# Web Origins: http://localhost:8000

# 4. Obter client secret
# Vá em Credentials e copie o Secret
```

### 4. Redis não conecta

#### Sintomas
```bash
# Erro de conexão Redis
redis.exceptions.ConnectionError: Error 111 connecting to localhost:6379
```

#### Soluções
```bash
# 1. Verificar se Redis está rodando
docker ps | grep redis

# 2. Verificar logs do Redis
cd docker && docker-compose -f docker-compose.dev.yml logs redis

# 3. Testar conexão
docker exec -it redis_ia_dev redis-cli -a redis_password ping

# 4. Reiniciar Redis
cd docker && docker-compose -f docker-compose.dev.yml restart redis
```

## 🔧 Problemas de Desenvolvimento

### 1. Formatação não funciona

#### Sintomas
```bash
# Erro do Black
Usage: black [OPTIONS] SRC ...
Error: No such option: --recursive

# Erro do isort
UserWarning: W0501: The following deprecated CLI flags were used and ignored: --recursive!
```

#### Soluções
```bash
# 1. Atualizar comandos no dev.ps1
# Remover --recursive dos comandos black e isort

# 2. Usar comandos corretos
poetry run black src/ tests/ scripts/
poetry run isort src/ tests/ scripts/

# 3. Verificar versões
poetry run black --version
poetry run isort --version
```

### 2. Testes falham

#### Sintomas
```bash
# Erro de importação
ImportError: cannot import name 'Settings' from 'src.core.config'
```

#### Soluções
```bash
# 1. Verificar se todas as dependências estão instaladas
poetry install

# 2. Verificar se o ambiente está ativo
poetry shell

# 3. Executar testes com verbose
poetry run pytest -v

# 4. Executar teste específico
poetry run pytest tests/test_api.py::test_health_check -v
```

#### Debug de Testes
```bash
# 1. Executar com debug
poetry run pytest --pdb

# 2. Executar com trace
poetry run pytest --trace

# 3. Verificar coverage
poetry run pytest --cov=src --cov-report=html

# 4. Verificar dependências de teste
poetry show --group test
```

### 3. MkDocs não funciona

#### Sintomas
```bash
# Erro de extensão
ERROR - Config value 'markdown_extensions': Failed to load extension 'pymdownx.arithmatex'
KeyError: 'mathjax'
```

#### Soluções
```bash
# 1. Simplificar configuração do mkdocs.yml
# Remover extensões problemáticas

# 2. Verificar dependências do MkDocs
poetry show | grep mkdocs

# 3. Reinstalar dependências
poetry install --group dev

# 4. Testar configuração
poetry run mkdocs build --strict
```

#### Configuração Mínima do MkDocs
```yaml
# mkdocs.yml simplificado
site_name: IA-MARKDOWN Documentation
theme:
  name: material

markdown_extensions:
  - admonition
  - codehilite
  - footnotes
  - meta

plugins:
  - search
```

## 🌐 Problemas de API

### 1. Endpoints não respondem

#### Sintomas
```bash
# Timeout de conexão
curl: (7) Failed to connect to localhost port 8000: Connection refused
```

#### Soluções
```bash
# 1. Verificar se a API está rodando
ps aux | grep uvicorn

# 2. Verificar portas em uso
netstat -tulpn | grep 8000

# 3. Iniciar servidor
poetry run uvicorn src.api.main:app --reload

# 4. Testar health check
curl http://localhost:8000/health
```

#### Debug da API
```bash
# 1. Executar com debug
poetry run uvicorn src.api.main:app --reload --log-level debug

# 2. Verificar logs
tail -f logs/app.log

# 3. Testar endpoints
curl -X GET "http://localhost:8000/health" -H "accept: application/json"

# 4. Verificar configuração
poetry run python -c "from src.core.config import settings; print(settings.database_url)"
```

### 2. Autenticação falha

#### Sintomas
```bash
# Erro de token inválido
HTTPException: 401 Unauthorized
detail: Token inválido
```

#### Soluções
```bash
# 1. Verificar configuração do Keycloak
echo $KEYCLOAK_URL
echo $KEYCLOAK_CLIENT_ID
echo $KEYCLOAK_CLIENT_SECRET

# 2. Obter token válido
curl -X POST "http://localhost:8080/auth/realms/ia-markdown/protocol/openid-connect/token" \
  -d "grant_type=password&client_id=ia-markdown-client&client_secret=SEU_CLIENT_SECRET&username=test_user&password=test123"

# 3. Usar token na API
curl -X GET "http://localhost:8000/chat" \
  -H "Authorization: Bearer SEU_TOKEN" \
  -H "Content-Type: application/json"
```

### 3. Rate limiting excessivo

#### Sintomas
```bash
# Erro de rate limit
HTTPException: 429 Too Many Requests
detail: Rate limit exceeded
```

#### Soluções
```bash
# 1. Verificar configuração de rate limiting
echo $RATE_LIMIT_PER_MINUTE
echo $RATE_LIMIT_PER_HOUR

# 2. Limpar cache do Redis
docker exec -it redis_ia_dev redis-cli -a redis_password FLUSHALL

# 3. Verificar rate limit atual
docker exec -it redis_ia_dev redis-cli -a redis_password KEYS "*rate_limit*"

# 4. Ajustar configuração
# Editar .env ou variáveis de ambiente
```

## 🧠 Problemas de IA

### 1. Gemini não funciona

#### Sintomas
```bash
# Erro de API key
google.generativeai.types.BlockedPromptException
Invalid API key
```

#### Soluções
```bash
# 1. Verificar API key
echo $GEMINI_API_KEY

# 2. Testar API key
poetry run python -c "
import google.generativeai as genai
genai.configure(api_key='SUA_API_KEY')
model = genai.GenerativeModel('gemini-pro')
response = model.generate_content('Hello')
print('API Key válida')
"

# 3. Obter nova API key
# Acessar: https://makersuite.google.com/app/apikey
```

### 2. Vectorstore não carrega

#### Sintomas
```bash
# Erro de vectorstore
RuntimeError: O modelo de embedding não foi carregado
```

#### Soluções
```bash
# 1. Verificar embeddings
poetry run python -c "
from src.data.vectorstore.vectorstore_handler import embeddings
print('Embeddings:', 'OK' if embeddings else 'FALHOU')
"

# 2. Verificar collections
poetry run python -c "
from src.data.vectorstore.vectorstore_handler import list_available_vectorstores
print('Collections:', list_available_vectorstores())
"

# 3. Verificar banco
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db -c "
SELECT DISTINCT collection_name FROM langchain_pg_embedding;
"
```

### 3. Processamento de documentos falha

#### Sintomas
```bash
# Erro de processamento
UnicodeDecodeError: 'utf-8' codec can't decode byte
```

#### Soluções
```bash
# 1. Verificar encoding do arquivo
file -i documento.md

# 2. Converter encoding
iconv -f ISO-8859-1 -t UTF-8 documento.md > documento_utf8.md

# 3. Verificar processador
poetry run python -c "
from src.data.vectorstore.ingestion import DocumentProcessor
processor = DocumentProcessor()
print('Processor OK')
"
```

## 🐳 Problemas Docker

### 1. Containers não iniciam

#### Sintomas
```bash
# Erro de porta em uso
Error response from daemon: driver failed programming external connectivity on endpoint
```

#### Soluções
```bash
# 1. Verificar portas em uso
netstat -tulpn | grep :5433
netstat -tulpn | grep :8080
netstat -tulpn | grep :6379

# 2. Parar containers conflitantes
docker stop $(docker ps -q)

# 3. Limpar recursos Docker
docker system prune -f

# 4. Reiniciar Docker
sudo systemctl restart docker
```

### 2. Volumes não persistem

#### Sintomas
```bash
# Dados perdidos após restart
# Banco vazio
```

#### Soluções
```bash
# 1. Verificar volumes
docker volume ls

# 2. Verificar dados do volume
docker run --rm -v ia-markdown_postgres_data:/data alpine ls -la /data

# 3. Backup dos dados
docker exec postgres_db_ia_dev pg_dump -U api_user ia_vector_db > backup.sql

# 4. Restore dos dados
docker exec -i postgres_db_ia_dev psql -U api_user ia_vector_db < backup.sql
```

### 3. Imagem não constrói

#### Sintomas
```bash
# Erro de build
ERROR: failed to solve: process "/bin/sh -c poetry install" did not exit with a code 0
```

#### Soluções
```bash
# 1. Limpar cache Docker
docker builder prune -f

# 2. Rebuild sem cache
docker build --no-cache -t ia-markdown:latest .

# 3. Verificar Dockerfile
# Verificar se todas as dependências estão corretas

# 4. Testar build local
poetry install
poetry run python -c "import src; print('Build OK')"
```

## 📊 Problemas de Performance

### 1. API lenta

#### Sintomas
```bash
# Response time alto
# Timeout de requisições
```

#### Soluções
```bash
# 1. Verificar uso de recursos
docker stats

# 2. Verificar logs de performance
tail -f logs/app.log | grep "processing_time"

# 3. Otimizar configurações
# Aumentar workers do uvicorn
poetry run uvicorn src.api.main:app --workers 4

# 4. Verificar cache Redis
docker exec -it redis_ia_dev redis-cli -a redis_password INFO memory
```

### 2. Banco lento

#### Sintomas
```bash
# Queries lentas
# Timeout de conexão
```

#### Soluções
```bash
# 1. Verificar índices
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db -c "
SELECT schemaname, tablename, indexname, indexdef 
FROM pg_indexes 
WHERE schemaname = 'public';
"

# 2. Analisar queries lentas
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db -c "
SELECT query, calls, total_time, mean_time 
FROM pg_stat_statements 
ORDER BY mean_time DESC 
LIMIT 10;
"

# 3. Otimizar configuração
# Ajustar shared_buffers, work_mem, etc.
```

### 3. Memória alta

#### Sintomas
```bash
# Uso de memória excessivo
# OOM (Out of Memory)
```

#### Soluções
```bash
# 1. Verificar uso de memória
free -h
docker stats

# 2. Limpar cache
docker system prune -f
poetry cache clear --all pypi

# 3. Otimizar configurações
# Reduzir workers, ajustar pool de conexões

# 4. Monitorar processos
ps aux --sort=-%mem | head -10
```

## 🔍 Scripts de Diagnóstico

### Health Check Completo
```bash
#!/bin/bash
# health_check_complete.sh

echo "🔍 Verificação Completa do Sistema"

echo "📦 Containers:"
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

echo "🌐 API Health:"
curl -s http://localhost:8000/health | jq .

echo "🗄️ Database:"
docker exec postgres_db_ia_dev pg_isready -U api_user

echo "🔴 Redis:"
docker exec redis_ia_dev redis-cli -a redis_password ping

echo "🔐 Keycloak:"
curl -s http://localhost:8080/health | jq .

echo "🧠 AI Components:"
poetry run python -c "
from src.data.vectorstore.vectorstore_handler import embeddings
print('Embeddings:', '✅' if embeddings else '❌')
"

echo "📊 Resources:"
echo "Memory: $(free -h | grep Mem | awk '{print $3"/"$2}')"
echo "Disk: $(df -h / | tail -1 | awk '{print $5}')"
echo "CPU: $(top -bn1 | grep "Cpu(s)" | awk '{print $2}')"

echo "✅ Verificação concluída!"
```

### Debug Script
```bash
#!/bin/bash
# debug.sh

echo "🐛 Debug do Sistema"

echo "1. Verificando variáveis de ambiente..."
env | grep -E "(DATABASE|GEMINI|KEYCLOAK|REDIS)" | sort

echo "2. Verificando conectividade..."
nc -zv localhost 5433 && echo "✅ PostgreSQL" || echo "❌ PostgreSQL"
nc -zv localhost 6379 && echo "✅ Redis" || echo "❌ Redis"
nc -zv localhost 8080 && echo "✅ Keycloak" || echo "❌ Keycloak"
nc -zv localhost 8000 && echo "✅ API" || echo "❌ API"

echo "3. Verificando logs..."
echo "--- Últimos logs da API ---"
docker logs --tail 20 ia-markdown-api 2>/dev/null || echo "Container não encontrado"

echo "4. Verificando configuração..."
poetry run python -c "
from src.core.config import settings
print('Database URL:', settings.database_url)
print('Gemini API Key:', '✅' if settings.gemini_api_key else '❌')
print('Keycloak URL:', settings.keycloak_url)
"

echo "🐛 Debug concluído!"
```

## 📞 Suporte

### Informações para Suporte
```bash
# Coletar informações do sistema
echo "=== Informações do Sistema ==="
echo "OS: $(uname -a)"
echo "Python: $(python --version)"
echo "Poetry: $(poetry --version)"
echo "Docker: $(docker --version)"
echo "Docker Compose: $(docker-compose --version)"

echo "=== Configuração ==="
cat .env | grep -v PASSWORD

echo "=== Logs de Erro ==="
tail -50 logs/error.log 2>/dev/null || echo "Arquivo de log não encontrado"

echo "=== Status dos Containers ==="
docker ps -a
```

### Contatos
- **Email**: matheuscamara@mti.mt.gov.br
- **GitHub Issues**: [Criar Issue](https://github.com/matheuscamara/ia-markdown/issues)
- **Documentação**: Esta documentação

---

Este guia de troubleshooting deve resolver a maioria dos problemas comuns encontrados no IA-MARKDOWN. Se o problema persistir, consulte a seção de suporte. 