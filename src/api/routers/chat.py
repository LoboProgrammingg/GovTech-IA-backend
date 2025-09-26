import os

from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, status

from ...ai.pipeline.stream import get_response_stream
from ...ai.retriever.retrievers import get_retriever_for_section
from ...ai.retriever.section import Section
from ...core.security import get_current_user
from ..logging_config import get_chat_logger
from ..schemas.chat import ChatRequest, ChatResponse

load_dotenv()

logger = get_chat_logger()
router = APIRouter(prefix="/chat", tags=["Chat"])

langsmith_tracing = os.getenv("LANGSMITH_TRACING")
langsmith_endpoint = os.getenv("LANGSMITH_ENDPOINT")
langsmith_api_key = os.getenv("LANGSMITH_API_KEY")
langsmith_project = os.getenv("LANGSMITH_PROJECT")

if langsmith_tracing and langsmith_tracing.lower() == "true":
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    if langsmith_endpoint:
        os.environ["LANGCHAIN_ENDPOINT"] = langsmith_endpoint
    if langsmith_api_key:
        os.environ["LANGCHAIN_API_KEY"] = langsmith_api_key
    if langsmith_project:
        os.environ["LANGCHAIN_PROJECT"] = langsmith_project
    logger.info(f"✅ Tracing com LangSmith ATIVO para o projeto: {langsmith_project}")
else:
    logger.info("⚠️ Tracing com LangSmith INATIVO.")


@router.post(
    "/test",
    response_model=ChatResponse,
    summary="Teste do pipeline sem autenticação",
)
async def test_chat_pipeline(request: ChatRequest):
    logger.info("🧪 Teste do pipeline de chat solicitado")
    try:
        response_content = await get_response_stream(
            question=request.pergunta,
            session_id=request.session_id,
            use_web_search=request.use_web_search,
            use_reflection=request.use_reflection,
        )
        logger.info("✅ Teste do pipeline concluído com sucesso")
        return ChatResponse(
            resposta=response_content,
            session_id=request.session_id,
            web_search_used=request.use_web_search,
            reflection_used=request.use_reflection,
        )
    except Exception as e:
        logger.error(f"❌ Erro durante a invocação do pipeline: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocorreu um erro interno ao processar sua pergunta.",
        )


@router.post(
    "/multi",
    response_model=ChatResponse,
    summary="Conversar com a IA utilizando todos os Vectorstores",
)
async def chat_with_all_vectorstores(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user),
):
    logger.info(
        f"💬 Chat solicitado por: {current_user.get('preferred_username', 'N/A')}"
    )
    try:
        logger.info("🔍 Verificando configuração dos retrievers...")
        for section in Section:
            retriever = get_retriever_for_section(section)
            if retriever:
                logger.info(f"✅ Retriever configurado para {section.value}")
            else:
                logger.warning(f"❌ Retriever NÃO configurado para {section.value}")

        response_content = await get_response_stream(
            question=request.pergunta,
            session_id=request.session_id,
            use_web_search=request.use_web_search,
            use_reflection=request.use_reflection,
        )
        logger.info("✅ Chat concluído com sucesso")
        return ChatResponse(
            resposta=response_content,
            session_id=request.session_id,
            web_search_used=request.use_web_search,
            reflection_used=request.use_reflection,
        )
    except Exception as e:
        logger.error(f"❌ Erro durante a invocação do pipeline: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocorreu um erro interno ao processar sua pergunta.",
        )
