from fastapi import APIRouter

from ...core.config import get_settings
from src.api.logging_config import get_router_logger

from ..utils.responses import success_response

logger = get_router_logger()
settings = get_settings()

router = APIRouter()

SERVICE_NAME = getattr(settings, "app_name", "ia-markdown-api")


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
            "service": SERVICE_NAME,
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
            "service": SERVICE_NAME,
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
            "service": SERVICE_NAME,
        },
    )
