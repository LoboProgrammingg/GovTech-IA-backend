# Comandos de Referência - IA-MARKDOWN

## 🚀 Comandos de Desenvolvimento

### Scripts Principais
```bash
# Formatar código
.\dev.bat format

# Executar testes
.\dev.bat test

# Iniciar servidor de desenvolvimento
.\dev.bat dev

# Executar linting
.\dev.bat lint

# Executar todas as verificações
.\dev.bat all

# Servir documentação
.\dev.bat docs-serve

# Construir documentação
.\dev.bat docs-build
```

### Poetry Commands
```bash
# Instalar dependências
poetry install

# Adicionar dependência
poetry add package_name

# Adicionar dependência de desenvolvimento
poetry add --group dev package_name

# Remover dependência
poetry remove package_name

# Atualizar dependências
poetry update

# Mostrar dependências
poetry show

# Mostrar dependências desatualizadas
poetry show --outdated

# Ativar ambiente virtual
poetry shell

# Executar comando no ambiente virtual
poetry run python script.py
```

### Python Commands
```bash
# Executar aplicação
poetry run uvicorn src.api.main:app --reload

# Executar com configuração específica
poetry run uvicorn src.api.main:app --host 0.0.0.0 --port 8000

# Executar em modo de produção
poetry run uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 🐳 Comandos Docker

### Docker Compose
```bash
# Iniciar serviços de desenvolvimento
cd docker
docker-compose -f docker-compose.dev.yml up -d

# Parar serviços
docker-compose -f docker-compose.dev.yml down

# Ver logs
docker-compose -f docker-compose.dev.yml logs -f

# Ver logs de serviço específico
docker-compose -f docker-compose.dev.yml logs -f api

# Rebuild containers
docker-compose -f docker-compose.dev.yml up --build

# Executar comando em container
docker-compose -f docker-compose.dev.yml exec api poetry run python script.py
```

### Docker Commands
```bash
# Listar containers
docker ps

# Listar containers parados
docker ps -a

# Parar container
docker stop container_name

# Remover container
docker rm container_name

# Ver logs de container
docker logs container_name

# Executar comando em container
docker exec -it container_name bash

# Ver uso de recursos
docker stats
```

### Docker Images
```bash
# Construir imagem
docker build -t ia-markdown:latest .

# Listar imagens
docker images

# Remover imagem
docker rmi image_name

# Tag imagem
docker tag ia-markdown:latest ia-markdown:v1.0.0
```

## 🗄️ Comandos de Banco de Dados

### PostgreSQL
```bash
# Conectar ao banco
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db

# Listar tabelas
\dt

# Ver estrutura de tabela
\d table_name

# Verificar extensão pgvector
\dx vector

# Consulta básica
SELECT * FROM langchain_pg_embedding LIMIT 10;

# Verificar collections
SELECT DISTINCT collection_name FROM langchain_pg_embedding;
```

### Alembic (Migrações)
```bash
# Aplicar migrações
poetry run alembic upgrade head

# Reverter migração
poetry run alembic downgrade -1

# Ver status das migrações
poetry run alembic current

# Ver histórico de migrações
poetry run alembic history

# Criar nova migração
poetry run alembic revision --autogenerate -m "description"

# Aplicar migração específica
poetry run alembic upgrade revision_id
```

## 🧪 Comandos de Testes

### Pytest
```bash
# Executar todos os testes
poetry run pytest

# Executar testes específicos
poetry run pytest tests/test_api.py

# Executar teste específico
poetry run pytest tests/test_api.py::test_health_check

# Executar com coverage
poetry run pytest --cov=src

# Executar com coverage detalhado
poetry run pytest --cov=src --cov-report=html

# Executar testes em paralelo
poetry run pytest -n auto

# Executar testes com verbose
poetry run pytest -v

# Executar testes que falharam
poetry run pytest --lf
```

### Testes Específicos
```bash
# Testes de web search
poetry run python test_web_search_specific.py

# Testes de LangSmith
poetry run python test_langsmith.py

# Testes de IA
poetry run python test_intelligent_search.py

# Testes de unidade
poetry run python test_unidade_completa.py
```

## 🔧 Comandos de Formatação

### Black (Formatador)
```bash
# Formatar arquivo específico
poetry run black src/api/main.py

# Formatar diretório
poetry run black src/

# Verificar sem formatar
poetry run black --check src/

# Formatar com configuração específica
poetry run black --line-length 100 src/
```

### isort (Organizador de Imports)
```bash
# Organizar imports
poetry run isort src/

# Verificar sem organizar
poetry run isort --check-only src/

# Organizar com configuração específica
poetry run isort --profile black src/
```

### Flake8 (Linter)
```bash
# Verificar código
poetry run flake8 src/

# Verificar com configuração específica
poetry run flake8 --max-line-length=88 src/

# Verificar arquivo específico
poetry run flake8 src/api/main.py
```

### MyPy (Type Checker)
```bash
# Verificar tipos
poetry run mypy src/

# Verificar arquivo específico
poetry run mypy src/api/main.py

# Verificar com configuração específica
poetry run mypy --strict src/
```

## 📊 Comandos de Monitoramento

### Logs
```bash
# Ver logs da aplicação
tail -f logs/app.log

# Ver logs de erro
tail -f logs/error.log

# Ver logs de acesso
tail -f logs/access.log

# Filtrar logs por nível
grep "ERROR" logs/app.log

# Ver logs das últimas 100 linhas
tail -n 100 logs/app.log
```

### Redis
```bash
# Conectar ao Redis
docker exec -it redis_ia_dev redis-cli -a redis_password

# Ver todas as chaves
KEYS *

# Ver valor de chave específica
GET key_name

# Ver TTL de chave
TTL key_name

# Limpar cache
FLUSHALL

# Ver informações do Redis
INFO
```

### PostgreSQL
```bash
# Ver estatísticas do banco
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db -c "
SELECT 
    schemaname,
    tablename,
    attname,
    n_distinct,
    correlation
FROM pg_stats 
WHERE schemaname = 'public';
"

# Ver tamanho das tabelas
docker exec -it postgres_db_ia_dev psql -U api_user -d ia_vector_db -c "
SELECT 
    table_name,
    pg_size_pretty(pg_total_relation_size(table_name))
FROM information_schema.tables 
WHERE table_schema = 'public';
"
```

## 🔍 Comandos de Debug

### Python Debug
```bash
# Executar com debug
poetry run python -m pdb script.py

# Executar com trace
poetry run python -m trace --trace script.py

# Executar com profile
poetry run python -m cProfile -o profile.stats script.py
```

### Network Debug
```bash
# Testar conectividade
curl http://localhost:8000/health

# Testar com headers
curl -H "Authorization: Bearer token" http://localhost:8000/chat

# Testar performance
curl -w "@curl-format.txt" -o /dev/null -s http://localhost:8000/health

# Verificar portas
netstat -tulpn | grep 8000
```

### Docker Debug
```bash
# Ver logs detalhados
docker logs --tail 100 -f container_name

# Ver uso de recursos
docker stats container_name

# Inspecionar container
docker inspect container_name

# Ver processos no container
docker exec container_name ps aux
```

## 📚 Comandos de Documentação

### MkDocs
```bash
# Servir documentação
poetry run mkdocs serve

# Construir documentação
poetry run mkdocs build

# Deploy da documentação
poetry run mkdocs gh-deploy

# Validar documentação
poetry run mkdocs build --strict
```

### Sphinx (Alternativa)
```bash
# Gerar documentação
poetry run sphinx-build -b html docs/ build/html

# Limpar build
poetry run sphinx-build -M clean docs/ build/
```

## 🚀 Comandos de Deploy

### Build
```bash
# Construir imagem de produção
docker build -t ia-markdown:prod -f docker/Dockerfile .

# Construir com cache
docker build --no-cache -t ia-markdown:prod .

# Construir multi-stage
docker build --target production -t ia-markdown:prod .
```

### Deploy
```bash
# Deploy com docker-compose
docker-compose -f docker-compose.yml up -d

# Deploy com variáveis específicas
docker-compose -f docker-compose.yml --env-file .env.prod up -d

# Rollback
docker-compose -f docker-compose.yml down
docker-compose -f docker-compose.yml up -d
```

## 🔧 Comandos de Manutenção

### Limpeza
```bash
# Limpar containers parados
docker container prune

# Limpar imagens não utilizadas
docker image prune

# Limpar volumes não utilizados
docker volume prune

# Limpar tudo
docker system prune -a

# Limpar cache do Poetry
poetry cache clear --all pypi
```

### Backup
```bash
# Backup do banco
docker exec postgres_db_ia_dev pg_dump -U api_user ia_vector_db > backup.sql

# Restore do banco
docker exec -i postgres_db_ia_dev psql -U api_user ia_vector_db < backup.sql

# Backup de volumes
docker run --rm -v ia-markdown_postgres_data:/data -v $(pwd):/backup alpine tar czf /backup/postgres_backup.tar.gz -C /data .
```

### Atualização
```bash
# Atualizar dependências
poetry update

# Atualizar containers
docker-compose -f docker-compose.dev.yml pull
docker-compose -f docker-compose.dev.yml up -d

# Atualizar Poetry
poetry self update
```

## 📋 Scripts Úteis

### Verificação de Saúde
```bash
#!/bin/bash
# health_check.sh

echo "🔍 Verificando saúde do sistema..."

# Verificar containers
echo "📦 Containers:"
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

# Verificar API
echo "🌐 API:"
curl -s http://localhost:8000/health | jq .

# Verificar banco
echo "🗄️ Banco:"
docker exec postgres_db_ia_dev pg_isready -U api_user

# Verificar Redis
echo "🔴 Redis:"
docker exec redis_ia_dev redis-cli -a redis_password ping

echo "✅ Verificação concluída!"
```

### Backup Automático
```bash
#!/bin/bash
# backup.sh

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="./backups"

mkdir -p $BACKUP_DIR

echo "💾 Iniciando backup..."

# Backup do banco
docker exec postgres_db_ia_dev pg_dump -U api_user ia_vector_db > $BACKUP_DIR/db_backup_$DATE.sql

# Backup de configurações
cp .env $BACKUP_DIR/env_backup_$DATE

echo "✅ Backup concluído: $BACKUP_DIR/"
```

---

Esta documentação fornece uma referência completa de todos os comandos úteis para desenvolvimento, manutenção e operação do IA-MARKDOWN. 