import asyncio
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import asyncpg
from dotenv import find_dotenv, load_dotenv

from src.data.vectorstore.ingestion import process_and_ingest_documents

_ = load_dotenv(find_dotenv())


async def setup_database():
    """Configura o banco de dados PostgreSQL com a extensão pgvector."""

    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("❌ DATABASE_URL não encontrada no arquivo .env")
        return False

    sync_url = database_url.replace("postgresql+asyncpg://", "postgresql://")
    # Ajustar para usar localhost quando executando fora do container
    if "db:5432" in sync_url:
        sync_url = sync_url.replace("db:5432", "localhost:5433")

    print(f"🔧 Conectando ao banco: {sync_url.replace('api_ia_mti', '***')}")

    try:
        conn = await asyncpg.connect(sync_url)

        result = await conn.fetchrow(
            "SELECT * FROM pg_extension WHERE extname = 'vector'"
        )

        if not result:
            print("📦 Instalando extensão pgvector...")
            await conn.execute("CREATE EXTENSION IF NOT EXISTS vector;")
            print("✅ Extensão pgvector instalada com sucesso!")
        else:
            print("✅ Extensão pgvector já está instalada.")

        result = await conn.fetchrow(
            "SELECT * FROM pg_extension WHERE extname = 'vector'"
        )

        if result:
            print("✅ Extensão pgvector está ativa e funcionando.")
        else:
            print("❌ Falha ao verificar a extensão pgvector.")
            return False

        await conn.close()
        return True

    except Exception as e:
        print(f"❌ Erro ao configurar o banco de dados: {e}")
        return False


async def main():
    """Função principal que executa todo o processo de setup."""

    print("🚀 Iniciando setup do banco de dados e ingestão de vetores...")
    print("=" * 60)

    required_vars = ["DATABASE_URL", "GEMINI_API_KEY"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]

    if missing_vars:
        print(f"❌ Variáveis de ambiente obrigatórias não encontradas: {missing_vars}")
        print("Por favor, configure o arquivo .env com as variáveis necessárias.")
        return

    db_success = await setup_database()
    if not db_success:
        print("❌ Falha na configuração do banco de dados. Abortando...")
        return

    print("\n" + "=" * 60)
    print("📚 Iniciando processo de ingestão de documentos...")

    try:
        result = process_and_ingest_documents()

        if result["status"] == "success":
            print("✅ Processo de ingestão concluído com sucesso!")
            print(f"📊 {result['message']}")
        else:
            print("❌ Falha no processo de ingestão.")

    except Exception as e:
        print(f"❌ Erro durante a ingestão: {e}")

    print("\n" + "=" * 60)
    print("🎉 Setup concluído!")


if __name__ == "__main__":
    asyncio.run(main())
