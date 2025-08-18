import logging
from typing import AsyncGenerator

from dotenv import find_dotenv, load_dotenv

from .handler import create_enhanced_memory_pipeline

_ = load_dotenv(find_dotenv())


async def get_response_stream(
    question: str,
    session_id: str,
    use_web_search: bool = False,
    use_reflection: bool = False,
):
    logging.debug(
        f"Iniciando processamento para a pergunta: {question} | Sessão: {session_id} | Web Search: {use_web_search} | Reflection: {use_reflection}"
    )
    pipeline = create_enhanced_memory_pipeline(
        use_web_search=use_web_search, use_reflection=use_reflection
    )

    try:
        response = await pipeline.ainvoke({
            "pergunta": question,
            "session_id": session_id
        })
        return response
    except Exception as e:
        logging.error(f"Erro durante o processamento: {e}")
        raise e


async def get_response_stream_async(
    question: str,
    session_id: str,
    use_web_search: bool = False,
    use_reflection: bool = False,
) -> AsyncGenerator[str, None]:
    """
    Gera resposta de forma assíncrona para streaming.
    """
    try:
        response = await get_response_stream(
            question, session_id, use_web_search, use_reflection
        )
        yield response
    except Exception as e:
        logging.error(f"Erro no streaming: {e}")
        yield f"Erro ao processar a pergunta: {str(e)}"
