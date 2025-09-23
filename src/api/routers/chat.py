import os
from fastapi import APIRouter, Depends, HTTPException, status
from ...core.config import get_settings
from ...ai.pipeline.stream import get_response_stream
from ...api.schemas.chat import ChatRequest, ChatResponse
from ...core.simple_auth import get_current_user
from ..logging_config import get_chat_logger
from ...ai.retriever.retrievers import get_retriever_for_section
from ...ai.retriever.section import Section


# =============================================================================
# CONFIGURAÇÃO DO LANGSMITH USANDO .ENV
# =============================================================================
settings = get_settings()

# Configurar LangSmith usando variáveis do .env
if hasattr(settings, 'langsmith_tracing') and settings.langsmith_tracing == "true":
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_ENDPOINT"] = getattr(settings, 'langsmith_endpoint', '')
    os.environ["LANGCHAIN_API_KEY"] = getattr(settings, 'langsmith_api_key', '')
    os.environ["LANGCHAIN_PROJECT"] = getattr(settings, 'langsmith_project', '')
    
    print("🔍 LangSmith configurado no chat router")
    print(f"   Projeto: {getattr(settings, 'langsmith_project', 'N/A')}")
else:
    print("⚠️ LangSmith não configurado - verificar variáveis do .env")

logger = get_chat_logger()

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post(
    "/test",
    response_model=ChatResponse,
    summary="Teste do pipeline sem autenticação",
    description="Endpoint de teste temporário para testar o pipeline sem autenticação.",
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
        logger.error(f"❌ Erro durante a invocação do pipeline: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocorreu um erro interno ao processar sua pergunta: {e}",
        )


@router.post(
    "/multi",
    response_model=ChatResponse,
    summary="Conversar com a IA utilizando todos os Vectorstores",
    description="Envia uma pergunta para a IA, utilizando todos os vectorstores disponíveis. Protegido por JWT.",
    dependencies=[Depends(get_current_user)],
)
async def chat_with_all_vectorstores(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user),
):
    logger.info(
        f"💬 Chat com todos os vectorstores solicitado - Usuário: {current_user.get('email', 'N/A')}"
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
        logger.error(f"❌ Erro durante a invocação do pipeline: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocorreu um erro interno ao processar sua pergunta: {e}",
        )
