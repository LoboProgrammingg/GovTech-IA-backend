"""
Router para endpoints de health check e monitoramento.
"""
from fastapi import APIRouter

from ..utils.responses import success_response

router = APIRouter()


@router.get(
    "/",
    summary="Healthcheck da API",
    description="Endpoint para monitoramento automatizado. Retorna 200 se a API estiver online.",
)
def healthcheck():
    """Endpoint de health check básico."""
    return success_response(
        message="API saudável", data={"status": "ok", "service": "ia-markdown-api"}
    )


@router.get(
    "/ready",
    summary="Readiness check",
    description="Verifica se a API está pronta para receber requisições.",
)
def readiness_check():
    """Endpoint de readiness check."""
    return success_response(
        message="API pronta", data={"status": "ready", "service": "ia-markdown-api"}
    )


@router.get(
    "/live",
    summary="Liveness check",
    description="Verifica se a API está viva e respondendo.",
)
def liveness_check():
    """Endpoint de liveness check."""
    return success_response(
        message="API viva", data={"status": "alive", "service": "ia-markdown-api"}
    )
