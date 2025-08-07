from functools import lru_cache

from sqlalchemy.ext.asyncio import AsyncSession

from ..ai.pipeline.handler import create_pipeline_with_separated_vectorstores
from .database import SessionLocal
from .logging_config import get_dependencies_logger

logger = get_dependencies_logger()


@lru_cache(maxsize=1)
def get_pipeline_multi_vs():
    try:
        logger.info("🔧 Carregando pipeline multi-vectorstore...")
        pipeline = create_pipeline_with_separated_vectorstores()
        logger.info("✅ Pipeline multi-vectorstore carregado com sucesso")
        return pipeline
    except Exception as e:
        logger.error(f"❌ Erro crítico ao carregar o pipeline: {e}")
        raise RuntimeError(f"Não foi possível inicializar o pipeline: {e}") from e


def get_pipeline_with_web_search(
    use_web_search: bool = False, use_reflection: bool = False
):
    """
    Retorna um pipeline configurado com ou sem busca na web e reflexão.
    Não usa cache para permitir diferentes configurações.
    """
    try:
        logger.info(
            f"🔧 Carregando pipeline com busca na web: {use_web_search}, reflexão: {use_reflection}"
        )
        logger.debug(
            f"🔍 Parâmetro use_web_search recebido: {use_web_search} (tipo: {type(use_web_search)})"
        )
        logger.debug(
            f"🔍 Parâmetro use_reflection recebido: {use_reflection} (tipo: {type(use_reflection)})"
        )

        pipeline = create_pipeline_with_separated_vectorstores(
            use_web_search=use_web_search, use_reflection=use_reflection
        )
        logger.info(
            f"✅ Pipeline carregado com sucesso. use_web_search: {use_web_search}, use_reflection: {use_reflection}"
        )
        return pipeline
    except Exception as e:
        logger.error(f"❌ Erro crítico ao carregar o pipeline: {e}")
        raise RuntimeError(f"Não foi possível inicializar o pipeline: {e}") from e


def get_active_pipeline(use_web_search: bool = False, use_reflection: bool = False):
    """
    Dependência para obter o pipeline ativo com suporte opcional à busca na web e reflexão.
    """
    return get_pipeline_with_web_search(use_web_search, use_reflection)


async def get_db() -> AsyncSession:
    """Dependência para obter uma sessão do banco de dados."""
    logger.debug("🔗 Obtendo sessão do banco de dados...")
    session = None
    try:
        session = SessionLocal()
        logger.debug("✅ Sessão do banco de dados obtida")
        yield session
    except Exception as e:
        logger.error(f"❌ Erro na sessão do banco: {e}")
        raise
    finally:
        if session:
            try:
                await session.close()
                logger.debug("🔒 Sessão do banco de dados fechada")
            except Exception as close_error:
                logger.error(f"❌ Erro ao fechar sessão: {close_error}")
