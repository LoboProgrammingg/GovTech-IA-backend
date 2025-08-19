import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from sqlalchemy.ext.asyncio import create_async_engine

from alembic import command
from alembic.config import Config
from src.core.config import get_settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def run_migrations():
    """Executa as migrações do banco de dados."""
    try:
        settings = get_settings()
        
        alembic_cfg = Config()
        alembic_cfg.set_main_option("script_location", "alembic")
        alembic_cfg.set_main_option("sqlalchemy.url", settings.DATABASE_URL)
        
        logger.info("Executando migrações do banco de dados...")
        
        command.upgrade(alembic_cfg, "head")
        
        logger.info("✅ Migrações executadas com sucesso!")
        
    except Exception as e:
        logger.error(f"❌ Erro ao executar migrações: {e}")
        sys.exit(1)


async def create_tables():
    """Cria as tabelas diretamente usando SQLAlchemy."""
    try:
        settings = get_settings()
        
        engine = create_async_engine(settings.DATABASE_URL)
        
        from src.api.models import Base
        
        logger.info("Criando tabelas...")
        
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        await engine.dispose()
        
        logger.info("✅ Tabelas criadas com sucesso!")
        
    except Exception as e:
        logger.error(f"❌ Erro ao criar tabelas: {e}")
        sys.exit(1)


async def main():
    """Função principal."""
    if len(sys.argv) > 1 and sys.argv[1] == "create-tables":
        await create_tables()
    else:
        await run_migrations()


if __name__ == "__main__":
    asyncio.run(main())
