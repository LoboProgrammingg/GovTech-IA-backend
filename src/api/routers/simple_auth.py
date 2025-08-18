from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from ...core.simple_auth import create_api_token, verify_jwt_token
from ..logging_config import get_auth_logger

logger = get_auth_logger()

router = APIRouter(
    prefix="/auth",
    tags=["Simple Authentication"],
)


class TokenRequest(BaseModel):
    username: str
    roles: list = ["user"]
    user_info: dict = {}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    username: str
    roles: list


@router.post(
    "/token",
    response_model=TokenResponse,
    summary="Gerar token JWT simples",
    description="Gera um token JWT para autenticação na API.",
)
async def create_token(request: TokenRequest):
    """Cria um token JWT simples para autenticação."""
    try:
        logger.info(f"🔑 Gerando token para usuário: {request.username}")
        
        token_data = create_api_token(
            username=request.username,
            roles=request.roles,
            user_info=request.user_info
        )
        
        logger.info(f"✅ Token gerado com sucesso para: {request.username}")
        return TokenResponse(**token_data)
        
    except Exception as e:
        logger.error(f"❌ Erro ao gerar token: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno ao gerar token"
        )


@router.post(
    "/validate",
    summary="Validar token JWT",
    description="Valida um token JWT e retorna informações do usuário.",
)
async def validate_token(token: str):
    """Valida um token JWT."""
    try:
        payload = verify_jwt_token(token)
        
        if payload:
            logger.info(f"✅ Token válido para usuário: {payload.get('username')}")
            return {
                "valid": True,
                "user_info": payload,
                "message": "Token válido"
            }
        else:
            logger.warning("❌ Token inválido")
            return {
                "valid": False,
                "message": "Token inválido ou expirado"
            }
            
    except Exception as e:
        logger.error(f"❌ Erro ao validar token: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno ao validar token"
        )


@router.get(
    "/info",
    summary="Informações de autenticação",
    description="Retorna informações sobre como usar a autenticação JWT.",
)
async def get_auth_info():
    """Retorna informações sobre a autenticação."""
    return {
        "auth_type": "JWT Simple",
        "description": "Autenticação JWT simples para a API",
        "usage": {
            "generate_token": "POST /auth/token",
            "validate_token": "POST /auth/validate",
            "header_format": "Authorization: Bearer <token>"
        },
        "example_request": {
            "username": "usuario_exemplo",
            "roles": ["user", "admin"],
            "user_info": {
                "name": "Nome do Usuário",
                "email": "usuario@exemplo.com"
            }
        }
    }
