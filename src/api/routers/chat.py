from fastapi import APIRouter, Depends, HTTPException, status

from ...api.dependencies import get_pipeline_with_web_search
from ...api.schemas.chat import ChatRequest, ChatResponse
from ...core.simple_auth import get_current_user
from ..logging_config import get_chat_logger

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
        pipeline = get_pipeline_with_web_search(
            request.use_web_search, request.use_reflection
        )

        config = {"configurable": {"session_id": request.session_id}}
        response_content = pipeline.invoke(
            {"pergunta": request.pergunta}, config=config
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
        pipeline = get_pipeline_with_web_search(
            request.use_web_search, request.use_reflection
        )

        from ...ai.retriever.retrievers import get_retriever_for_section
        from ...ai.retriever.section import Section

        logger.info("🔍 Verificando configuração dos retrievers...")
        for section in Section:
            retriever = get_retriever_for_section(section)
            if retriever:
                logger.info(f"✅ Retriever configurado para {section.value}")
            else:
                logger.warning(f"❌ Retriever NÃO configurado para {section.value}")

        config = {"configurable": {"session_id": request.session_id}}
        response_content = pipeline.invoke(
            {"pergunta": request.pergunta}, config=config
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
