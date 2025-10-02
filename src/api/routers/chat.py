import os

from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse

# O nome da função foi mantido como no seu arquivo original, mas aponte-o
# para a função `stream_chat_response` que criamos no handler.py
from ...ai.memory.database_memory import database_memory_handler
from ...ai.pipeline.handler import stream_chat_response as get_response_stream
from ...ai.retriever.retrievers import get_retriever_for_section
from ...ai.retriever.section import Section
from ...core.security import get_current_user
from ..logging_config import get_chat_logger
from ..schemas.chat import ChatRequest

load_dotenv()

logger = get_chat_logger()
router = APIRouter(prefix="/chat", tags=["Chat"])

# Configuração do LangSmith Tracing (mantida como estava)
langsmith_tracing = os.getenv("LANGSMITH_TRACING")
if langsmith_tracing and langsmith_tracing.lower() == "true":
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_ENDPOINT"] = os.getenv("LANGSMITH_ENDPOINT", "")
    os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGSMITH_API_KEY", "")
    os.environ["LANGCHAIN_PROJECT"] = os.getenv("LANGSMITH_PROJECT", "")
    logger.info(
        f"✅ Tracing com LangSmith ATIVO para o projeto: {os.environ.get('LANGCHAIN_PROJECT')}"
    )
else:
    logger.info("⚠️ Tracing com LangSmith INATIVO.")


@router.post(
    "/test",
    summary="Teste do pipeline sem autenticação com streaming",
)
async def test_chat_pipeline(request: ChatRequest):
    """
    Endpoint de teste que invoca o pipeline de chat em modo streaming.
    A resposta é enviada em tempo real para o cliente.
    """
    logger.info(
        f"🧪 Rota /test (stream) iniciada. SessionID: {request.session_id}, WebSearch: {request.use_web_search}, Reflection: {request.use_reflection}"
    )

    async def stream_generator():
        """Gerador assíncrono que produz os chunks da resposta."""
        try:
            logger.info(f"Invocando stream para a pergunta: '{request.pergunta[:50]}...'")
            full_response = ""
            async for chunk in get_response_stream(
                pergunta=request.pergunta,
                session_id=request.session_id,
                use_web_search=request.use_web_search,
                use_reflection=request.use_reflection,
            ):
                full_response += chunk
                yield chunk
            # Salva a resposta completa do assistente no banco de dados após o stream
            await database_memory_handler.add_message(
                request.session_id, "assistant", full_response
            )
            logger.info(f"✅ Stream concluído e resposta salva para a SessionID: {request.session_id}.")
        except Exception as e:
            logger.error(
                f"❌ Erro na rota /test (stream) para SessionID '{request.session_id}'. Erro: {e}",
                exc_info=True,
            )
            yield "Ocorreu um erro interno ao processar sua pergunta. Por favor, verifique os logs."

    return StreamingResponse(stream_generator(), media_type="text/event-stream")


@router.post(
    "/multi",
    summary="Conversar com a IA utilizando todos os Vectorstores com streaming",
)
async def chat_with_all_vectorstores(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user),
):
    """
    Endpoint principal que invoca o pipeline de chat em modo streaming para usuários autenticados.
    A resposta é enviada em tempo real para o cliente.
    """
    username = current_user.get("preferred_username", "N/A")
    logger.info(
        f"💬 Rota /multi (stream) iniciada por '{username}'. SessionID: {request.session_id}, WebSearch: {request.use_web_search}, Reflection: {request.use_reflection}"
    )

    async def stream_generator():
        """Gerador assíncrono que produz os chunks da resposta."""
        try:
            logger.info(
                f"Invocando pipeline (stream) para o usuário '{username}' com a pergunta: '{request.pergunta[:50]}...'"
            )
            full_response = ""
            async for chunk in get_response_stream(
                pergunta=request.pergunta,
                session_id=request.session_id,
                use_web_search=request.use_web_search,
                use_reflection=request.use_reflection,
            ):
                full_response += chunk
                yield chunk
            # Salva a resposta completa do assistente no banco de dados após o stream
            await database_memory_handler.add_message(
                request.session_id, "assistant", full_response
            )
            logger.info(
                f"✅ Stream concluído e resposta salva para o usuário '{username}' (SessionID: {request.session_id})."
            )
        except Exception as e:
            logger.error(
                f"❌ Erro na rota /multi (stream) para o usuário '{username}' (SessionID: {request.session_id}). Erro: {e}",
                exc_info=True,
            )
            yield "Ocorreu um erro interno ao processar sua pergunta. Por favor, verifique os logs."

    return StreamingResponse(stream_generator(), media_type="text/event-stream")

