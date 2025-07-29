import logging
from typing import AsyncGenerator

from dotenv import find_dotenv, load_dotenv

from ..memory.memory_handler import get_session_history
from .handler import create_pipeline_with_separated_vectorstores

_ = load_dotenv(find_dotenv())


def get_response_stream(question: str, session_id: str, use_web_search: bool = False):
    logging.debug(
        f"Iniciando processamento para a pergunta: {question} | Sessão: {session_id} | Web Search: {use_web_search}"
    )
    pipeline = create_pipeline_with_separated_vectorstores(
        use_web_search=use_web_search
    )

    config = {"configurable": {"session_id": session_id}}

    try:
        response = pipeline.invoke({"pergunta": question}, config=config)
        return response
    except Exception as e:
        logging.error(f"Erro durante o processamento: {e}")
        raise e


async def get_response_stream_async(
    question: str, session_id: str, use_web_search: bool = False
) -> AsyncGenerator[str, None]:
    """
    Gera resposta de forma assíncrona para streaming.
    """
    try:
        response = get_response_stream(question, session_id, use_web_search)
        yield response
    except Exception as e:
        logging.error(f"Erro no streaming: {e}")
        yield f"Erro ao processar a pergunta: {str(e)}"
