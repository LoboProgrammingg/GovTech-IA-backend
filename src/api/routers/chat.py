from fastapi import APIRouter, Depends, HTTPException, status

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
    import os

    print("🔍 DEBUG LANGSMITH NO ENDPOINT:")
    print(f"LANGSMITH_TRACING: {os.getenv('LANGSMITH_TRACING')}")
    print(
        f"LANGSMITH_API_KEY: {os.getenv('LANGSMITH_API_KEY')[:10] if os.getenv('LANGSMITH_API_KEY') else 'NÃO CONFIGURADO'}..."
    )
    print(f"LANGSMITH_PROJECT: {os.getenv('LANGSMITH_PROJECT')}")
    print(f"LANGSMITH_ENDPOINT: {os.getenv('LANGSMITH_ENDPOINT')}")

    print(f"🔍 DEBUG: Request recebido:")
    print(f"   - pergunta: {request.pergunta}")
    print(f"   - session_id: {request.session_id}")
    print(f"   - use_web_search: {request.use_web_search}")
    print(f"   - use_reflection: {request.use_reflection}")
    print(f"   - tipo do use_web_search: {type(request.use_web_search)}")
    print(f"   - tipo do use_reflection: {type(request.use_reflection)}")

    try:
        pipeline = get_pipeline_with_web_search(
            request.use_web_search, request.use_reflection
        )
        print(f"PIPELINE TYPE: {type(pipeline)}")

        config = {"configurable": {"session_id": request.session_id}}
        response_content = pipeline.invoke(
            {"pergunta": request.pergunta}, config=config
        )
        return ChatResponse(
            resposta=response_content,
            session_id=request.session_id,
            web_search_used=request.use_web_search,
            reflection_used=request.use_reflection,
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
    description='Envia uma pergunta para a IA, utilizando todos os vectorstores disponíveis. Protegido por JWT.\n\nExemplo de payload:\n```json\n{\n  "pergunta": "Quais são os principais riscos da UGGOV?",\n  "session_id": "abc123",\n  "use_web_search": false,\n  "use_reflection": false\n}\n```\nRespostas de erro: 401 (não autenticado), 500 (erro interno de processamento).',
    dependencies=[Depends(get_current_user)],
)
async def chat_with_all_vectorstores(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user),
):
    try:
        pipeline = get_pipeline_with_web_search(
            request.use_web_search, request.use_reflection
        )

        config = {"configurable": {"session_id": request.session_id}}
        response_content = pipeline.invoke(
            {"pergunta": request.pergunta}, config=config
        )
        return ChatResponse(
            resposta=response_content,
            session_id=request.session_id,
            web_search_used=request.use_web_search,
            reflection_used=request.use_reflection,
        )
    except Exception as e:
        print(f"!!! [API CHAT MULTI] ERRO DURANTE A INVOCAÇÃO DO PIPELINE: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ocorreu um erro interno ao processar sua pergunta: {e}",
        )
