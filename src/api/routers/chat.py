from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, status

from ...ai.pipeline.handler import create_pipeline_with_separated_vectorstores
from ...api.dependencies import get_pipeline_with_web_search
from ...api.schemas.chat import ChatRequest, ChatResponse
from ...core.keycloak import get_current_user

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post(
    "/test",
    response_model=ChatResponse,
    summary="Teste do pipeline sem autenticação",
    description="Endpoint de teste temporário para testar o pipeline sem autenticação.",
)
async def test_chat_pipeline(
    request: ChatRequest,
):
    try:
        # Criar pipeline com configuração de busca na web
        pipeline = get_pipeline_with_web_search(request.use_web_search)

        config = {"configurable": {"session_id": request.session_id}}
        response_content = pipeline.invoke(
            {"pergunta": request.pergunta}, config=config
        )
        return ChatResponse(
            resposta=response_content,
            session_id=request.session_id,
            web_search_used=request.use_web_search,
        )
    except Exception as e:
        print(f"!!! [API CHAT TEST] ERRO DURANTE A INVOCAÇÃO DO PIPELINE: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocorreu um erro interno ao processar sua pergunta: {e}",
        )


@router.post(
    "/multi",
    response_model=ChatResponse,
    summary="Conversar com a IA utilizando todos os Vectorstores",
    description='Envia uma pergunta para a IA, utilizando todos os vectorstores disponíveis. Protegido por JWT.\n\nExemplo de payload:\n```json\n{\n  "pergunta": "Quais são os principais riscos da UGGOV?",\n  "session_id": "abc123",\n  "use_web_search": false\n}\n```\nRespostas de erro: 401 (não autenticado), 500 (erro interno de processamento).',
    dependencies=[Depends(get_current_user)],
)
async def chat_with_all_vectorstores(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user),
):
    try:
        # Criar pipeline com configuração de busca na web
        pipeline = get_pipeline_with_web_search(request.use_web_search)

        config = {"configurable": {"session_id": request.session_id}}
        response_content = pipeline.invoke(
            {"pergunta": request.pergunta}, config=config
        )
        return ChatResponse(
            resposta=response_content,
            session_id=request.session_id,
            web_search_used=request.use_web_search,
        )
    except Exception as e:
        print(f"!!! [API CHAT MULTI] ERRO DURANTE A INVOCAÇÃO DO PIPELINE: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocorreu um erro interno ao processar sua pergunta: {e}",
        )
