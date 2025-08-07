from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from .logging_config import get_database_logger
from .settings import get_settings

logger = get_database_logger()

settings = get_settings()

logger.info("🔗 Configurando conexão com banco de dados...")
logger.debug(f"📍 URL do banco: {settings.database_url}")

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
    """Context manager para gerenciar sessões do banco de dados de forma segura."""
    logger.debug("🔗 Abrindo sessão do banco de dados...")
    session = None
    try:
        session = SessionLocal()
        logger.debug("✅ Sessão do banco de dados aberta")
        yield session

        if session.in_transaction():
            await session.commit()
            logger.debug("✅ Transação commitada com sucesso")
        else:
            logger.debug("ℹ️ Nenhuma transação ativa para commit")

    except Exception as e:
        logger.error(f"❌ Erro na transação: {e}")
        if session and session.in_transaction():
            await session.rollback()
            logger.debug("🔄 Transação revertida")
        raise
    finally:
        if session:
            try:
                await session.close()
                logger.debug("🔒 Sessão do banco de dados fechada")
            except Exception as close_error:
                logger.error(f"❌ Erro ao fechar sessão: {close_error}")
