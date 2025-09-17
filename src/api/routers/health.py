from fastapi import APIRouter

from ...core.config import settings
from ..logging_config import get_router_logger
from ..utils.responses import success_response

logger = get_router_logger()

router = APIRouter()


@router.get(
    "/",
    summary="Healthcheck da API",
    description="Endpoint para monitoramento automatizado. Retorna 200 se a API estiver online.",
)
def healthcheck():
    logger.info("🏥 Health check solicitado")
    return success_response(
        message="API saudável",
        data={
            "status": "ok",
            "service": (
                settings.app_name
                if hasattr(settings, "app_name")
                else "ia-markdown-api"
            ),
        },
    )


@router.get(
    "/ready",
    summary="Readiness check",
    description="Verifica se a API está pronta para receber requisições.",
)
def readiness_check():
    logger.info("✅ Readiness check solicitado")
    return success_response(
        message="API pronta",
        data={
            "status": "ready",
            "service": (
                settings.app_name
                if hasattr(settings, "app_name")
                else "ia-markdown-api"
            ),
        },
    )


@router.get(
    "/live",
    summary="Liveness check",
    description="Verifica se a API está viva e respondendo.",
)
def liveness_check():
    logger.info("💓 Liveness check solicitado")
    return success_response(
        message="API viva",
        data={
            "status": "alive",
            "service": (
                settings.app_name
                if hasattr(settings, "app_name")
                else "ia-markdown-api"
            ),
        },
    )
