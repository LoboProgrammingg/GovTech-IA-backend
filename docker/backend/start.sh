#!/bin/bash

echo "🚀 Iniciando container da API MTI..."

# Aguardar banco de dados
echo "⏳ Aguardando banco de dados..."
while ! nc -z postgres_db_ia_backend 5432; do
  sleep 1
done
echo "✅ Banco de dados disponível!"

# Executar migrações
echo "🔄 Executando migrações..."
alembic upgrade head
echo "✅ Migrações concluídas!"

# Configurar prompts iniciais
echo "📝 Configurando prompts iniciais..."
python scripts/setup_prompt_configs.py
echo "✅ Prompts configurados!"

# Iniciar aplicação
echo "🚀 Iniciando aplicação FastAPI..."
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
