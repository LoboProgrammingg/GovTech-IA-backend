#!/bin/bash

echo "🚀 Iniciando IA-MARKDOWN Backend..."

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
        
        # Extrair parâmetros da URL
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

run_migrations() {
    echo "🔄 Executando migrações Alembic..."
    
    echo "🧹 Verificando versões do banco..."
    python -c "
import asyncio
import asyncpg
import os
from urllib.parse import urlparse

async def fix_alembic_versions():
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
        
        # Verificar se há versões conflitantes
        result = await conn.fetch('SELECT version_num FROM alembic_version')
        versions = [row['version_num'] for row in result]
        
        if 'remove_users_table_001' in versions or len(versions) > 1:
            print('⚠️ Versões conflitantes detectadas, limpando...')
            await conn.execute('DELETE FROM alembic_version')
            await conn.execute(\"INSERT INTO alembic_version (version_num) VALUES ('001_initial_schema')\")
            print('✅ Versões corrigidas')
        
        await conn.close()
    except Exception as e:
        print(f'⚠️ Erro ao verificar versões: {e}')

asyncio.run(fix_alembic_versions())
"
    
    echo "📦 Aplicando migrações..."
    alembic upgrade head
    
    if [ $? -eq 0 ]; then
        echo "✅ Migrações executadas com sucesso"
    else
        echo "❌ Erro ao executar migrações, tentando criar tabelas diretamente..."
        python -c "
import asyncio
import sys
import os
sys.path.append('/app')

async def create_tables_directly():
    try:
        from src.core.config import get_settings
        from sqlalchemy.ext.asyncio import create_async_engine
        from src.api.models import Base
        
        settings = get_settings()
        engine = create_async_engine(settings.DATABASE_URL)
        
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        await engine.dispose()
        print('✅ Tabelas criadas diretamente')
    except Exception as e:
        print(f'❌ Erro ao criar tabelas: {e}')
        sys.exit(1)

asyncio.run(create_tables_directly())
"
    fi
}

create_vectors() {
    echo "📚 Criando vetores dos documentos..."
    
    if [ ! -d "/app/docs" ]; then
        echo "⚠️ Pasta docs não encontrada, pulando criação de vetores"
        return 0
    fi
    
    markdown_files=$(find /app/docs -name "*.md" | wc -l)
    if [ $markdown_files -eq 0 ]; then
        echo "⚠️ Nenhum arquivo markdown encontrado, pulando criação de vetores"
        return 0
    fi
    
    echo "📄 Encontrados $markdown_files arquivos markdown para processar"
    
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

main() {
    wait_for_db
    
    echo "🔄 Executando setup completo..."
    /app/scripts/setup.sh
    
    create_vectors
    
    echo "🚀 Iniciando aplicação..."
    exec "$@"
}

main "$@"
