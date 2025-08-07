from typing import Any, Dict, List

from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel, Field

from ...ai.tools.config import ReflectionConfig, WebSearchConfig
from ...ai.tools.reflection import create_reflection_tool
from ...ai.tools.web_search import search_web_and_format
from ..auth_utils import simple_auth
from ..logging_config import get_tools_logger

logger = get_tools_logger()

router = APIRouter(
    prefix="/tools",
    tags=["Tools Management"],
)


class WebSearchTestRequest(BaseModel):
    """Request model para teste de busca na web."""

    query: str = Field(
        ..., description="Query para busca na web", min_length=3, max_length=500
    )
    num_results: int = Field(default=3, description="Número de resultados", ge=1, le=10)


class ReflectionTestRequest(BaseModel):
    """Request model para teste de reflexão."""

    question: str = Field(
        ..., description="Pergunta para reflexão", min_length=5, max_length=1000
    )
    thinking_steps: int = Field(
        default=3, description="Número de passos de pensamento", ge=1, le=10
    )


class WebSearchConfigResponse(BaseModel):
    """Response model para configurações de busca na web."""

    enabled: bool = Field(..., description="Se a busca na web está habilitada")
    provider: str = Field(..., description="Provedor de busca atual")
    num_results: int = Field(..., description="Número padrão de resultados")
    timeout: int = Field(..., description="Timeout em segundos")
    keywords: List[str] = Field(
        ..., description="Palavras-chave que ativam busca na web"
    )
    has_api_key: bool = Field(..., description="Se tem API key configurada")


class ReflectionConfigResponse(BaseModel):
    """Response model para configurações de reflexão."""

    enabled: bool = Field(..., description="Se a reflexão está habilitada")
    thinking_steps: int = Field(
        ..., description="Número padrão de passos de pensamento"
    )
    keywords: List[str] = Field(..., description="Palavras-chave que ativam reflexão")


class WebSearchTestResponse(BaseModel):
    """Response model para teste de busca na web."""

    query: str = Field(..., description="Query testada")
    results: str = Field(..., description="Resultados formatados")
    status: str = Field(..., description="Status do teste")


class ReflectionTestResponse(BaseModel):
    """Response model para teste de reflexão."""

    question: str = Field(..., description="Pergunta testada")
    result: Dict[str, Any] = Field(..., description="Resultado da reflexão")
    status: str = Field(..., description="Status do teste")


@router.get(
    "/web-search/config",
    summary="Obter configurações da busca na web",
    description="Retorna as configurações atuais da ferramenta de busca na web.",
    response_model=WebSearchConfigResponse,
)
async def get_web_search_config(request: Request):
    """Retorna as configurações da busca na web."""
    user_info = simple_auth(request)
    logger.info(
        f"🌐 Configurações de busca na web solicitadas por: {user_info.get('preferred_username')}"
    )

    config = WebSearchConfig.get_config()

    response = WebSearchConfigResponse(
        enabled=WebSearchConfig.is_web_search_enabled(),
        provider=config["provider"],
        num_results=config["num_results"],
        timeout=config["timeout"],
        keywords=config["keywords"],
        has_api_key=bool(config["serper_api_key"]),
    )

    logger.info(
        f"✅ Configurações de busca na web retornadas para: {user_info.get('preferred_username')}"
    )
    return response


@router.post(
    "/web-search/test",
    summary="Testar busca na web",
    description="Testa a funcionalidade de busca na web com uma query específica.",
    response_model=WebSearchTestResponse,
)
async def test_web_search(request: Request, test_request: WebSearchTestRequest):
    """Testa a funcionalidade de busca na web."""
    user_info = simple_auth(request)
    logger.info(
        f"🧪 Teste de busca na web solicitado por: {user_info.get('preferred_username')} - Query: {test_request.query[:50]}..."
    )

    try:
        results = search_web_and_format(test_request.query, test_request.num_results)

        response = WebSearchTestResponse(
            query=test_request.query, results=results, status="success"
        )

        logger.info(
            f"✅ Teste de busca na web concluído para: {user_info.get('preferred_username')}"
        )
        return response

    except Exception as e:
        logger.error(f"❌ Erro no teste de busca na web: {e}")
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
async def get_reflection_config(request: Request):
    """Retorna as configurações da reflexão."""
    user_info = simple_auth(request)
    logger.info(
        f"🧠 Configurações de reflexão solicitadas por: {user_info.get('preferred_username')}"
    )

    config = ReflectionConfig.get_config()

    response = ReflectionConfigResponse(
        enabled=ReflectionConfig.is_reflection_enabled(),
        thinking_steps=config["thinking_steps"],
        keywords=config["keywords"],
    )

    logger.info(
        f"✅ Configurações de reflexão retornadas para: {user_info.get('preferred_username')}"
    )
    return response


@router.post(
    "/reflection/test",
    summary="Testar reflexão",
    description="Testa a funcionalidade de reflexão com uma pergunta específica.",
    response_model=ReflectionTestResponse,
)
async def test_reflection(request: Request, test_request: ReflectionTestRequest):
    """Testa a funcionalidade de reflexão."""
    user_info = simple_auth(request)
    logger.info(
        f"🧪 Teste de reflexão solicitado por: {user_info.get('preferred_username')} - Pergunta: {test_request.question[:50]}..."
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
            f"✅ Teste de reflexão concluído para: {user_info.get('preferred_username')}"
        )
        return response

    except Exception as e:
        logger.error(f"❌ Erro no teste de reflexão: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao testar reflexão: {str(e)}",
        )


@router.get(
    "/status",
    summary="Status geral das ferramentas",
    description="Retorna o status geral de todas as ferramentas disponíveis.",
)
async def get_tools_status(request: Request):
    """Retorna o status geral das ferramentas."""
    user_info = simple_auth(request)
    logger.info(
        f"📊 Status das ferramentas solicitado por: {user_info.get('preferred_username')}"
    )

    web_search_config = WebSearchConfig.get_config()
    reflection_config = ReflectionConfig.get_config()

    status_info = {
        "web_search": {
            "enabled": WebSearchConfig.is_web_search_enabled(),
            "provider": web_search_config["provider"],
            "has_api_key": bool(web_search_config["serper_api_key"]),
            "keywords_count": len(web_search_config["keywords"]),
        },
        "reflection": {
            "enabled": ReflectionConfig.is_reflection_enabled(),
            "thinking_steps": reflection_config["thinking_steps"],
            "keywords_count": len(reflection_config["keywords"]),
        },
        "timestamp": "2025-08-06T13:55:00Z",
    }

    logger.info(
        f"✅ Status das ferramentas retornado para: {user_info.get('preferred_username')}"
    )
    return status_info
