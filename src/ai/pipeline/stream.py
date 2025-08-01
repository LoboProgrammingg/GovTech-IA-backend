import logging
from typing import AsyncGenerator

from dotenv import find_dotenv, load_dotenv

from .handler import create_pipeline_with_separated_vectorstores

_ = load_dotenv(find_dotenv())


def get_response_stream(
    question: str,
    session_id: str,
    use_web_search: bool = False,
    use_reflection: bool = False,
):
    logging.debug(
        f"Iniciando processamento para a pergunta: {question} | Sessão: {session_id} | Web Search: {use_web_search} | Reflection: {use_reflection}"
    )
    pipeline = create_pipeline_with_separated_vectorstores(
        use_web_search=use_web_search, use_reflection=use_reflection
    )

    config = {"configurable": {"session_id": session_id}}

    try:
        response = pipeline.invoke({"pergunta": question}, config=config)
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
        response = get_response_stream(
            question, session_id, use_web_search, use_reflection
        )
        yield response
    except Exception as e:
        logging.error(f"Erro no streaming: {e}")
        yield f"Erro ao processar a pergunta: {str(e)}"
