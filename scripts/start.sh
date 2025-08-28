echo "🚀 Iniciando IA-MARKDOWN Backend..."

if [ -f "/app/.env" ]; then
    echo "📄 Carregando variáveis do arquivo .env..."
    export $(cat /app/.env | grep -v '^#' | xargs)
    echo "✅ Variáveis carregadas do .env"
else
    echo "⚠️ Arquivo .env não encontrado"
fi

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

check_tables_exist() {
    echo "🔍 Verificando se as tabelas já existem..."
    
    python -c "
import asyncio
import asyncpg
import os
from urllib.parse import urlparse

async def check_tables():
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

        # Verificar se as tabelas principais já existem
        tables_to_check = [
            'conversation_sessions',
            'conversation_messages', 
            'pipeline_configs',
            'prompt_configs'
        ]
        
        existing_tables = []
        for table in tables_to_check:
            result = await conn.fetch(f\"SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = '{table}')\")
            if result[0]['exists']:
                existing_tables.append(table)
        
        await conn.close()
        
        if len(existing_tables) >= 3:  # Se pelo menos 3 das 4 tabelas existem
            print('✅ Tabelas já existem, pulando migrações Alembic')
            exit(0)
        else:
            print('⚠️ Tabelas não encontradas, executando migrações Alembic')
            exit(1)
            
    except Exception as e:
        print(f'❌ Erro ao verificar tabelas: {e}')
        exit(1)

asyncio.run(check_tables())
"
    
    return $?
}

run_migrations() {
    echo "🔄 Executando migrações Alembic..."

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

    check_pgvector

    if check_tables_exist; then
        echo "✅ Tabelas já existem, pulando migrações"
    else
        run_migrations
    fi

    create_vectors

    echo "🚀 Iniciando aplicação..."
    exec "$@"
}

main "$@"