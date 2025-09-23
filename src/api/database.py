import os
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from ..core.config import get_settings
from .logging_config import get_database_logger

logger = get_database_logger()

settings = get_settings()


def get_database_url() -> str:
    """Ajusta a URL do banco de dados para o ambiente Docker se necessário."""
    database_url = settings.database_url

    # Se estiver rodando dentro do container Docker, ajustar para usar 'db:5432'
    # Se estiver rodando dentro do container Docker, ajustar para usar "db:5432"
    if os.path.exists("/.dockerenv"):
        # Em container Docker, usar db:5432
        if "localhost:5433" in database_url:
            database_url = database_url.replace("localhost:5433", "db:5432")
        elif "127.0.0.1:5433" in database_url:
            database_url = database_url.replace("127.0.0.1:5433", "db:5432")
    else:
        # Em desenvolvimento local, usar localhost:5433
        if "db:5432" in database_url:
            database_url = database_url.replace("db:5432", "localhost:5433")
    return database_url


logger.info("🔗 Configurando conexão com banco de dados...")

engine = create_async_engine(
    get_database_url(),
    future=True,
    echo=False,
    poolclass=NullPool,
    pool_pre_ping=True,
)
logger.info("✅ Engine do banco de dados configurado com sucesso")

# Usando async_sessionmaker ao invés de sessionmaker para AsyncSession
SessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


@asynccontextmanager
async def get_db_session():
    """Context manager para sessões do banco de dados."""
    session = None
    try:
        session = SessionLocal()
        yield session

        if session.in_transaction():
            await session.commit()

    except Exception as e:
        logger.error(f"❌ Erro na transação: {e}")
        if session and session.in_transaction():
            await session.rollback()
        raise
    finally:
        if session:
            try:
                await session.close()
            except Exception as close_error:
                logger.error(f"❌ Erro ao fechar sessão: {close_error}")


async def get_db():
    """Dependency para FastAPI que retorna uma sessão do banco."""
    async with get_db_session() as session:
        yield session
