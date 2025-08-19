#!/bin/bash

echo "🚀 Setup completo do IA-MARKDOWN-PROJECTS"
echo "========================================"

wait_for_db() {
    echo "⏳ Aguardando banco de dados..."
    local max_attempts=30
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if python -c "
import asyncio
import asyncpg
import os
from urllib.parse import urlparse

async def check_db():
    try:
        db_url = os.getenv('DATABASE_URL')
        if not db_url:
            return False
        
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
    except:
        return False

result = asyncio.run(check_db())
exit(0 if result else 1)
" 2>/dev/null; then
            echo "✅ Banco de dados conectado!"
            return 0
        fi
        
        echo "⏳ Tentativa $attempt/$max_attempts - Banco ainda não está disponível..."
        sleep 5
        attempt=$((attempt + 1))
    done
    
    echo "❌ Timeout: Banco de dados não ficou disponível"
    return 1
}

fix_alembic_versions() {
    echo "🧹 Verificando versões do Alembic..."
    python -c "
import asyncio
import asyncpg
import os
from urllib.parse import urlparse

async def fix_versions():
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
        
        # Verificar se a tabela alembic_version existe
        try:
            result = await conn.fetch('SELECT version_num FROM alembic_version')
            versions = [row['version_num'] for row in result]
            
            # Se há versões conflitantes, limpar
            if 'remove_users_table_001' in versions or len(versions) > 1:
                print('⚠️ Versões conflitantes detectadas, limpando...')
                await conn.execute('DELETE FROM alembic_version')
                await conn.execute(\"INSERT INTO alembic_version (version_num) VALUES ('001_initial_schema')\")
                print('✅ Versões corrigidas')
            else:
                print('✅ Versões do Alembic estão corretas')
                
        except Exception as e:
            print('⚠️ Tabela alembic_version não existe, criando...')
            await conn.execute('CREATE TABLE IF NOT EXISTS alembic_version (version_num VARCHAR(32) PRIMARY KEY)')
            await conn.execute(\"INSERT INTO alembic_version (version_num) VALUES ('001_initial_schema')\")
            print('✅ Tabela alembic_version criada')
        
        await conn.close()
    except Exception as e:
        print(f'⚠️ Erro ao verificar versões: {e}')

asyncio.run(fix_versions())
"
}

run_migrations() {
    echo "📦 Executando migrações Alembic..."
    
    fix_alembic_versions
    
    alembic upgrade head
    
    if [ $? -eq 0 ]; then
        echo "✅ Migrações executadas com sucesso"
    else
        echo "⚠️ Erro nas migrações, tentando criar tabelas diretamente..."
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

verify_tables() {
    echo "🔍 Verificando tabelas criadas..."
    python -c "
import asyncio
import asyncpg
import os
from urllib.parse import urlparse

async def verify_tables():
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
        
        # Verificar tabelas essenciais
        tables = ['conversation_sessions', 'conversation_messages', 'conversation_summaries', 'conversation_entities']
        missing_tables = []
        
        for table in tables:
            result = await conn.fetch(f\"SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = '{table}')\")
            if not result[0]['exists']:
                missing_tables.append(table)
        
        if missing_tables:
            print(f'❌ Tabelas faltando: {missing_tables}')
            await conn.close()
            return False
        else:
            print('✅ Todas as tabelas foram criadas com sucesso')
            await conn.close()
            return True
            
    except Exception as e:
        print(f'❌ Erro ao verificar tabelas: {e}')
        return False

result = asyncio.run(verify_tables())
exit(0 if result else 1)
"
}

create_directories() {
    echo "📁 Criando diretórios necessários..."
    
    mkdir -p /app/api_config
    
    if [ ! -f "/app/api_config/pipeline_configs.json" ]; then
        echo '{
  "multi_vectorstore": {
    "model": "gemini-2.5-pro",
    "temperature": 0.2,
    "max_output_tokens": 65536,
    "thinking_budget": 2000
  }
}' > /app/api_config/pipeline_configs.json
        echo "✅ Arquivo de configuração criado"
    fi
}

main() {
    echo "🔄 Iniciando setup completo..."
    
    if ! wait_for_db; then
        echo "❌ Falha no setup: Banco de dados não disponível"
        exit 1
    fi
    
    create_directories
    
    run_migrations
    
    if verify_tables; then
        echo "🎉 Setup completo realizado com sucesso!"
        echo "✅ Banco de dados configurado"
        echo "✅ Tabelas criadas"
        echo "✅ Migrações aplicadas"
        echo "✅ Diretórios configurados"
        echo ""
        echo "🚀 O sistema está pronto para uso!"
    else
        echo "❌ Falha no setup: Tabelas não foram criadas corretamente"
        exit 1
    fi
}

main "$@"
