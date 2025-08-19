#!/bin/bash

# Script de inicialização que executa migrações e inicia a aplicação

echo "🚀 Iniciando IA-MARKDOWN Backend..."

# Carregar variáveis do .env se existir
if [ -f "/app/.env" ]; then
    echo "📄 Carregando variáveis do arquivo .env..."
    export $(cat /app/.env | grep -v '^#' | xargs)
    echo "✅ Variáveis carregadas do .env"
else
    echo "⚠️ Arquivo .env não encontrado"
fi

# Função para aguardar o banco estar pronto
wait_for_db() {
    echo "⏳ Aguardando banco de dados..."
    while ! python -c "
import asyncio
import asyncpg
import os
from urllib.parse import urlparse

async def check_db():
    try:
        db_url = os.getenv('DATABASE_URL')
        if not db_url:
            print('DATABASE_URL não configurada')
            return False

        # Imprimir a URL para debug (sem mostrar a senha completa)
        masked_url = db_url.replace(db_url.split('://')[1].split('@')[0].split(':')[1], '***')
        print(f'🔗 Tentando conectar com: {masked_url}')

        # Extrair parâmetros da URL
        parsed = urlparse(db_url.replace('postgresql+asyncpg://', 'postgresql://'))
        host = parsed.hostname
        port = parsed.port or 5432
        user = parsed.username
        password = parsed.password
        database = parsed.path[1:] if parsed.path else 'postgres'

        print(f'📋 Parâmetros de conexão:')
        print(f'   Host: {host}')
        print(f'   Porta: {port}')
        print(f'   Usuário: {user}')
        print(f'   Database: {database}')

        conn = await asyncpg.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database
        )
        await conn.close()
        return True
    except Exception as e:
        print(f'Erro ao conectar: {e}')
        return False

result = asyncio.run(check_db())
if result:
    print('✅ Banco de dados conectado')
    exit(0)
else:
    print('❌ Falha ao conectar ao banco')
    exit(1)
" 2>/dev/null; do
    echo "⏳ Aguardando banco de dados estar disponível..."
    sleep 5
done
}

# Função para verificar e instalar pgvector
check_pgvector() {
    echo "🔍 Verificando extensão pgvector..."

    python -c "
import asyncio
import asyncpg
import os
from urllib.parse import urlparse

async def check_and_install_pgvector():
    try:
        db_url = os.getenv('DATABASE_URL')
        parsed = urlparse(db_url.replace('postgresql+asyncpg://', 'postgresql://'))
        host = parsed.hostname
        port = parsed.port or 5432
        user = parsed.username
        password = parsed.password
        database = parsed.path[1:] if parsed.path else 'postgres'

        conn = await asyncpg.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database
        )

        # Verificar se pgvector está instalado
        result = await conn.fetch(\"SELECT * FROM pg_extension WHERE extname = 'vector'\")

        if len(result) > 0:
            print('✅ Extensão pgvector já está instalada')
        else:
            print('⚠️ Extensão pgvector não encontrada, tentando instalar...')

            # Tentar instalar pgvector
            try:
                await conn.execute('CREATE EXTENSION IF NOT EXISTS vector')
                print('✅ Extensão pgvector instalada com sucesso')
            except Exception as e:
                print(f'❌ Erro ao instalar pgvector: {e}')
                print('🔧 Certifique-se de que o pgvector está disponível no PostgreSQL')
                exit(1)

        # Verificar versão do pgvector
        version_result = await conn.fetch(\"SELECT extversion FROM pg_extension WHERE extname = 'vector'\")
        if version_result:
            print(f'📋 Versão do pgvector: {version_result[0][\"extversion\"]}')

        await conn.close()

    except Exception as e:
        print(f'❌ Erro ao verificar pgvector: {e}')
        exit(1)

asyncio.run(check_and_install_pgvector())
"

    if [ $? -eq 0 ]; then
        echo "✅ Verificação do pgvector concluída"
    else
        echo "❌ Falha na verificação do pgvector"
        exit 1
    fi
}

# Função para executar migrações
run_migrations() {
    echo "🔄 Executando migrações Alembic..."

    # Verificar se há múltiplas heads
    if alembic heads | grep -q "Multiple head revisions"; then
        echo "⚠️ Detectadas múltiplas heads, aplicando todas..."
        alembic upgrade heads
    else
        echo "✅ Aplicando migrações..."
        alembic upgrade head
    fi

    if [ $? -eq 0 ]; then
        echo "✅ Migrações executadas com sucesso"
    else
        echo "❌ Erro ao executar migrações"
        exit 1
    fi
}

# Função para criar vetores dos documentos
create_vectors() {
    echo "📚 Criando vetores dos documentos..."

    # Verificar se a pasta docs existe
    if [ ! -d "/app/docs" ]; then
        echo "⚠️ Pasta docs não encontrada, pulando criação de vetores"
        return 0
    fi

    # Verificar se há arquivos markdown
    markdown_files=$(find /app/docs -name "*.md" | wc -l)
    if [ $markdown_files -eq 0 ]; then
        echo "⚠️ Nenhum arquivo markdown encontrado, pulando criação de vetores"
        return 0
    fi

    echo "📄 Encontrados $markdown_files arquivos markdown para processar"

    # Executar criação de vetores
    python -c "
import sys
import os
sys.path.append('/app')

try:
    from src.data.vectorstore.ingestion import process_and_ingest_documents
    result = process_and_ingest_documents()
    print('✅ Vetores criados com sucesso')
    print(f'📊 Resultado: {result}')
except Exception as e:
    print(f'❌ Erro ao criar vetores: {e}')
    exit(1)
"

    if [ $? -eq 0 ]; then
        echo "✅ Vetores criados com sucesso"
    else
        echo "❌ Erro ao criar vetores"
        exit 1
    fi
}

# Função principal
main() {
    # Aguardar banco estar pronto
    wait_for_db

    # Verificar e instalar pgvector
    check_pgvector

    # Executar migrações
    run_migrations

    # Criar vetores dos documentos
    create_vectors

    # Iniciar aplicação
    echo "🚀 Iniciando aplicação..."
    exec "$@"
}

# Executar função principal com os argumentos passados
main "$@"