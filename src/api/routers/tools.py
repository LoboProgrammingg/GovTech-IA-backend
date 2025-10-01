import os  # <-- Importação adicionada
from datetime import datetime
from typing import Any, Dict, List

from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from ...ai.tools.config import ReflectionConfig, WebSearchConfig
from ...ai.tools.reflection import create_reflection_tool
from ...ai.tools.web_search import async_search_web_and_format
from ...core.security import get_current_user
from ..logging_config import get_tools_logger

load_dotenv()

logger = get_tools_logger()


router = APIRouter(
    prefix="/tools",
    tags=["Tools Management"],
)


class WebSearchTestRequest(BaseModel):
    query: str = Field(
        ..., description="Query para busca na web", min_length=3, max_length=500
    )
    num_results: int = Field(default=3, description="Número de resultados", ge=1, le=10)


class ReflectionTestRequest(BaseModel):
    question: str = Field(
        ..., description="Pergunta para reflexão", min_length=5, max_length=1000
    )
    thinking_steps: int = Field(
        default=3, description="Número de passos de pensamento", ge=1, le=10
    )


class WebSearchConfigResponse(BaseModel):
    enabled: bool = Field(..., description="Se a busca na web está habilitada")
    provider: str = Field(..., description="Provedor de busca atual")
    num_results: int = Field(..., description="Número padrão de resultados")
    timeout: int = Field(..., description="Timeout em segundos")
    keywords: List[str] = Field(
        ..., description="Palavras-chave que ativam busca na web"
    )
    has_api_key: bool = Field(..., description="Se tem API key configurada")


class ReflectionConfigResponse(BaseModel):
    enabled: bool = Field(..., description="Se a reflexão está habilitada")
    thinking_steps: int = Field(
        ..., description="Número padrão de passos de pensamento"
    )
    keywords: List[str] = Field(..., description="Palavras-chave que ativam reflexão")


class WebSearchTestResponse(BaseModel):
    query: str = Field(..., description="Query testada")
    results: str = Field(..., description="Resultados formatados")
    status: str = Field(..., description="Status do teste")


class ReflectionTestResponse(BaseModel):
    question: str = Field(..., description="Pergunta testada")
    result: Dict[str, Any] = Field(..., description="Resultado da reflexão")
    status: str = Field(..., description="Status do teste")


@router.get(
    "/web-search/config",
    summary="Obter configurações da busca na web",
    description="Retorna as configurações atuais da ferramenta de busca na web.",
    response_model=WebSearchConfigResponse,
)
async def get_web_search_config(current_user: dict = Depends(get_current_user)):
    logger.info(
        f"🌐 Configurações de busca na web solicitadas por: {current_user.get('preferred_username')}"
    )

    config = WebSearchConfig.get_config()

    response = WebSearchConfigResponse(
        enabled=WebSearchConfig.is_web_search_enabled(),
        provider="tavily",
        num_results=config["num_results"],
        timeout=config["timeout"],
        keywords=config["keywords"],
        # --- ALTERADO AQUI ---
        # Verifica diretamente a variável de ambiente.
        has_api_key=bool(os.getenv("TAVILY_API_KEY")),
    )

    logger.info(
        f"✅ Configurações de busca na web retornadas para: {current_user.get('preferred_username')}"
    )
    return response


@router.post(
    "/web-search/test",
    summary="Testar busca na web",
    description="Testa a funcionalidade de busca na web com uma query específica.",
    response_model=WebSearchTestResponse,
)
async def test_web_search(
    test_request: WebSearchTestRequest, current_user: dict = Depends(get_current_user)
):
    logger.info(
        f"🧪 Teste de busca na web solicitado por: {current_user.get('preferred_username')} - Query: {test_request.query[:50]}..."
    )

    try:
        results = await async_search_web_and_format(
            test_request.query, test_request.num_results
        )

        response = WebSearchTestResponse(
            query=test_request.query, results=results, status="success"
        )

        logger.info(
            f"✅ Teste de busca na web concluído para: {current_user.get('preferred_username')}"
        )
        return response

    except Exception as e:
        logger.error(f"❌ Erro no teste de busca na web: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao testar busca na web: {str(e)}",
        )


@router.get(
    "/reflection/config",
    summary="Obter configurações da reflexão",
    description="Retorna as configurações atuais da ferramenta de reflexão.",
    response_model=ReflectionConfigResponse,
)
async def get_reflection_config(current_user: dict = Depends(get_current_user)):
    logger.info(
        f"🧠 Configurações de reflexão solicitadas por: {current_user.get('preferred_username')}"
    )

    config = ReflectionConfig.get_config()

    response = ReflectionConfigResponse(
        enabled=ReflectionConfig.is_reflection_enabled(),
        thinking_steps=config["thinking_steps"],
        keywords=config["keywords"],
    )

    logger.info(
        f"✅ Configurações de reflexão retornadas para: {current_user.get('preferred_username')}"
    )
    return response


@router.post(
    "/reflection/test",
    summary="Testar reflexão",
    description="Testa a funcionalidade de reflexão com uma pergunta específica.",
    response_model=ReflectionTestResponse,
)
async def test_reflection(
    test_request: ReflectionTestRequest, current_user: dict = Depends(get_current_user)
):
    logger.info(
        f"🧪 Teste de reflexão solicitado por: {current_user.get('preferred_username')} - Pergunta: {test_request.question[:50]}..."
    )

    try:
        tool = create_reflection_tool()
        result = tool._run(
            question=test_request.question, thinking_steps=test_request.thinking_steps
        )

        response = ReflectionTestResponse(
            question=test_request.question, result=result, status="success"
        )

        logger.info(
            f"✅ Teste de reflexão concluído para: {current_user.get('preferred_username')}"
        )
        return response

    except Exception as e:
        logger.error(f"❌ Erro no teste de reflexão: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao testar reflexão: {str(e)}",
        )


@router.get(
    "/status",
    summary="Status geral das ferramentas",
    description="Retorna o status geral de todas as ferramentas disponíveis.",
)
async def get_tools_status(current_user: dict = Depends(get_current_user)):
    logger.info(
        f"📊 Status das ferramentas solicitado por: {current_user.get('preferred_username')}"
    )

    web_search_config = WebSearchConfig.get_config()
    reflection_config = ReflectionConfig.get_config()

    status_info = {
        "web_search": {
            "enabled": WebSearchConfig.is_web_search_enabled(),
            "provider": "tavily",
            "has_api_key": bool(os.getenv("TAVILY_API_KEY", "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")),
            "keywords_count": len(web_search_config["keywords"]),
        },
        "reflection": {
            "enabled": ReflectionConfig.is_reflection_enabled(),
            "thinking_steps": reflection_config["thinking_steps"],
            "keywords_count": len(reflection_config["keywords"]),
        },
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }

    logger.info(
        f"✅ Status das ferramentas retornado para: {current_user.get('preferred_username')}"
    )
    return status_info
