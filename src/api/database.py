from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from ..core.config import get_settings
from .logging_config import get_database_logger

logger = get_database_logger()

settings = get_settings()

logger.info("🔗 Configurando conexão com banco de dados...")

engine = create_async_engine(
    settings.database_url,
    future=True,
    echo=False,
    poolclass=NullPool,
    pool_pre_ping=True,
)
logger.info("✅ Engine do banco de dados configurado com sucesso")

SessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


@asynccontextmanager
async def get_db_session():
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
