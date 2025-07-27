#!/usr/bin/env python3
"""
Script para configurar a extensão pgvector no PostgreSQL.
"""

import sys
import os
import asyncio
import asyncpg
from dotenv import find_dotenv, load_dotenv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_ = load_dotenv(find_dotenv())


def get_database_url():
    """Obtém a URL do banco de dados do arquivo .env."""
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise ValueError("DATABASE_URL não encontrada no arquivo .env")
    
    # Converter de SQLAlchemy para asyncpg
    if database_url.startswith("postgresql+asyncpg://"):
        database_url = database_url.replace("postgresql+asyncpg://", "postgresql://")
    
    return database_url


async def setup_pgvector():
    """Configura a extensão pgvector no PostgreSQL."""
    database_url = get_database_url()
    
    print("🔧 Configurando extensão pgvector no PostgreSQL...")
    print(f"📊 URL do banco: {database_url}")
    
    try:
        # Conectar ao PostgreSQL
        conn = await asyncpg.connect(database_url)
        print("✅ Conectado ao PostgreSQL")
        
        # Verificar se a extensão já existe
        result = await conn.fetchval(
            "SELECT EXISTS(SELECT 1 FROM pg_extension WHERE extname = 'vector')"
        )
        
        if result:
            print("✅ Extensão pgvector já está instalada")
        else:
            print("📦 Instalando extensão pgvector...")
            await conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
            print("✅ Extensão pgvector instalada com sucesso")
        
        # Verificar se a extensão está funcionando
        version = await conn.fetchval("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
        print(f"📊 Versão da extensão pgvector: {version}")
        
        # Testar criação de uma tabela com vetores
        await conn.execute("""
            DROP TABLE IF EXISTS test_vectors;
            CREATE TABLE test_vectors (
                id SERIAL PRIMARY KEY,
                embedding vector(768)
            );
        """)
        print("✅ Teste de criação de tabela com vetores: OK")
        
        # Limpar tabela de teste
        await conn.execute("DROP TABLE test_vectors")
        print("🧹 Tabela de teste removida")
        
        await conn.close()
        print("✅ Configuração do pgvector concluída com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro ao configurar pgvector: {e}")
        raise


def main():
    """Função principal."""
    print("🚀 CONFIGURAÇÃO DO PGVECTOR")
    print("=" * 40)
    
    try:
        asyncio.run(setup_pgvector())
        print("\n🎉 Configuração concluída! Agora você pode executar a migração.")
    except Exception as e:
        print(f"\n❌ Erro na configuração: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main() 