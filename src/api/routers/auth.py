import time
from typing import Dict, Optional

import httpx
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from ...core.config import settings
from ...core.keycloak import verify_jwt_token
from ..logging_config import get_auth_logger

logger = get_auth_logger()

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)

valid_tokens_cache: Dict[str, dict] = {}


class TokenRequest(BaseModel):
    """Schema para requisição de token."""

    username: str = Field(..., description="Nome de usuário", example="admin.mti")
    password: str = Field(..., description="Senha do usuário", example="admin123")
    client_id: str = Field(
        default="ia-markdown-client", description="ID do cliente Keycloak"
    )
    grant_type: str = Field(default="password", description="Tipo de grant")


class TokenResponse(BaseModel):
    """Schema para resposta de token."""

    access_token: str = Field(..., description="Token de acesso JWT")
    expires_in: int = Field(..., description="Tempo de expiração em segundos")
    refresh_token: str = Field(..., description="Token de refresh")
    token_type: str = Field(..., description="Tipo do token (Bearer)")
    scope: str = Field(..., description="Escopo do token")


class RefreshRequest(BaseModel):
    """Schema para requisição de refresh token."""

    refresh_token: str = Field(..., description="Token de refresh")
    client_id: str = Field(
        default="ia-markdown-client", description="ID do cliente Keycloak"
    )


class ValidateResponse(BaseModel):
    """Schema para resposta de validação."""

    valid: bool = Field(..., description="Se o token é válido")
    user_info: Optional[dict] = Field(None, description="Informações do usuário")
    roles: Optional[list] = Field(None, description="Roles do usuário")
    message: str = Field(..., description="Mensagem descritiva")
    access_granted: bool = Field(..., description="Se o acesso foi concedido")


class ValidateRequest(BaseModel):
    """Schema para requisição de validação."""

    token: str = Field(..., description="Token JWT para validar")


@router.post(
    "/token",
    summary="Obter token JWT",
    description="Obtém um token JWT do Keycloak usando credenciais de usuário.",
    response_model=TokenResponse,
)
async def get_token(request: TokenRequest):
    """Obtém um token JWT do Keycloak."""
    try:
        logger.info(f"🔑 Solicitando token para usuário: {request.username}")

        token_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/token"

        data = {
            "grant_type": request.grant_type,
            "client_id": request.client_id,
            "username": request.username,
            "password": request.password,
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                token_url,
                data=data,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=30.0,
            )

            if response.status_code != 200:
                logger.error(
                    f"❌ Erro ao obter token: {response.status_code} - {response.text}"
                )
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Credenciais inválidas ou erro no Keycloak",
                )

            token_data = response.json()
            logger.info(f"✅ Token obtido com sucesso para: {request.username}")

            return TokenResponse(
                access_token=token_data["access_token"],
                expires_in=token_data["expires_in"],
                refresh_token=token_data["refresh_token"],
                token_type=token_data["token_type"],
                scope=token_data.get("scope", ""),
            )

    except httpx.TimeoutException:
        logger.error("❌ Timeout ao conectar com Keycloak")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Serviço Keycloak indisponível",
        )
    except Exception as e:
        logger.error(f"❌ Erro inesperado ao obter token: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor",
        )


@router.post(
    "/refresh",
    summary="Renovar token JWT",
    description="Renova um token JWT usando o refresh token.",
    response_model=TokenResponse,
)
async def refresh_token(request: RefreshRequest):
    """Renova um token JWT usando refresh token."""
    try:
        logger.info("🔄 Renovando token JWT")

        token_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/token"

        data = {
            "grant_type": "refresh_token",
            "client_id": request.client_id,
            "refresh_token": request.refresh_token,
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                token_url,
                data=data,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=30.0,
            )

            if response.status_code != 200:
                logger.error(
                    f"❌ Erro ao renovar token: {response.status_code} - {response.text}"
                )
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Refresh token inválido ou expirado",
                )

            token_data = response.json()
            logger.info("✅ Token renovado com sucesso")

            return TokenResponse(
                access_token=token_data["access_token"],
                expires_in=token_data["expires_in"],
                refresh_token=token_data["refresh_token"],
                token_type=token_data["token_type"],
                scope=token_data.get("scope", ""),
            )

    except httpx.TimeoutException:
        logger.error("❌ Timeout ao conectar com Keycloak")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Serviço Keycloak indisponível",
        )
    except Exception as e:
        logger.error(f"❌ Erro inesperado ao renovar token: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor",
        )


@router.post(
    "/validate",
    summary="Validar token JWT e conceder acesso",
    description="Valida um token JWT e concede acesso a todos os endpoints protegidos.",
    response_model=ValidateResponse,
)
async def validate_token_and_grant_access(request: ValidateRequest):
    """Valida um token JWT e concede acesso a todos os endpoints."""
    try:
        logger.info("🔍 Validando token JWT e concedendo acesso")

        token_info = verify_jwt_token(request.token)

        user_info = {
            "sub": token_info.get("sub"),
            "preferred_username": token_info.get("preferred_username"),
            "name": token_info.get("name"),
            "email": token_info.get("email"),
            "email_verified": token_info.get("email_verified"),
        }

        roles = []
        if "realm_access" in token_info and "roles" in token_info["realm_access"]:
            roles.extend(token_info["realm_access"]["roles"])

        if "resource_access" in token_info:
            for resource, access in token_info["resource_access"].items():
                if "roles" in access:
                    roles.extend(access["roles"])

        has_admin_role = "admin" in roles

        valid_tokens_cache[request.token] = {
            "user_info": user_info,
            "roles": roles,
            "has_admin": has_admin_role,
            "validated_at": time.time(),
            "exp": token_info.get("exp", 0),
        }

        logger.info(
            f"✅ Token válido para usuário: {user_info.get('preferred_username')}"
        )
        logger.info(f"✅ Acesso concedido a todos os endpoints")

        return ValidateResponse(
            valid=True,
            user_info=user_info,
            roles=roles,
            message="Token válido e acesso concedido a todos os endpoints",
            access_granted=True,
        )

    except Exception as e:
        logger.error(f"❌ Token inválido: {e}")
        return ValidateResponse(
            valid=False,
            user_info=None,
            roles=None,
            message="Token inválido ou expirado",
            access_granted=False,
        )


@router.get(
    "/validate",
    summary="Validar token JWT",
    description="Valida um token JWT e retorna informações do usuário.",
    response_model=ValidateResponse,
)
async def validate_token(token: str):
    """Valida um token JWT e retorna informações do usuário."""
    try:
        logger.info("🔍 Validando token JWT")

        if token in valid_tokens_cache:
            cached_info = valid_tokens_cache[token]
            current_time = time.time()

            if current_time < cached_info["exp"]:
                logger.info(
                    f"✅ Token encontrado no cache para usuário: {cached_info['user_info'].get('preferred_username')}"
                )
                return ValidateResponse(
                    valid=True,
                    user_info=cached_info["user_info"],
                    roles=cached_info["roles"],
                    message="Token válido (do cache)",
                    access_granted=True,
                )
            else:
                del valid_tokens_cache[token]

        token_info = verify_jwt_token(token)

        user_info = {
            "sub": token_info.get("sub"),
            "preferred_username": token_info.get("preferred_username"),
            "name": token_info.get("name"),
            "email": token_info.get("email"),
            "email_verified": token_info.get("email_verified"),
        }

        roles = []
        if "realm_access" in token_info and "roles" in token_info["realm_access"]:
            roles.extend(token_info["realm_access"]["roles"])

        if "resource_access" in token_info:
            for resource, access in token_info["resource_access"].items():
                if "roles" in access:
                    roles.extend(access["roles"])

        logger.info(
            f"✅ Token válido para usuário: {user_info.get('preferred_username')}"
        )

        return ValidateResponse(
            valid=True,
            user_info=user_info,
            roles=roles,
            message="Token válido",
            access_granted=True,
        )

    except Exception as e:
        logger.error(f"❌ Token inválido: {e}")
        return ValidateResponse(
            valid=False,
            user_info=None,
            roles=None,
            message="Token inválido ou expirado",
            access_granted=False,
        )


@router.get(
    "/info",
    summary="Informações de autenticação",
    description="Retorna informações sobre como usar a autenticação na API.",
)
async def get_auth_info():
    """Retorna informações sobre autenticação."""
    return {
        "message": "Informações de autenticação",
        "keycloak_url": settings.keycloak_url,
        "realm": settings.keycloak_realm,
        "client_id": "ia-markdown-client",
        "endpoints": {
            "get_token": "POST /api/v1/auth/token",
            "refresh_token": "POST /api/v1/auth/refresh",
            "validate_token": "POST /api/v1/auth/validate",
            "validate_token_get": "GET /api/v1/auth/validate",
        },
        "instructions": [
            "1. Use POST /api/v1/auth/token para obter um token JWT",
            "2. Use POST /api/v1/auth/validate para validar o token e conceder acesso",
            "3. Após validação, você pode acessar todos os endpoints protegidos",
            "4. O token fica em cache por 5 minutos",
        ],
        "example_token_request": {"username": "admin.mti", "password": "admin123"},
        "example_validate_request": {"token": "eyJhbGciOiJSUzI1NiIs..."},
    }


def is_token_valid(token: str) -> bool:
    """Verifica se um token está válido no cache."""
    logger.debug(f"🔍 Verificando token: {token[:20]}...")
    logger.debug(f"🔍 Tokens no cache: {list(valid_tokens_cache.keys())}")

    if token in valid_tokens_cache:
        cached_info = valid_tokens_cache[token]
        current_time = time.time()
        logger.debug(
            f"🔍 Token encontrado no cache, exp: {cached_info['exp']}, current: {current_time}"
        )

        is_valid = current_time < cached_info["exp"]
        logger.debug(f"🔍 Token válido: {is_valid}")
        return is_valid

    logger.debug(f"🔍 Token não encontrado no cache")
    return False


def get_user_info_from_token(token: str) -> Optional[dict]:
    """Obtém informações do usuário de um token válido."""
    if token in valid_tokens_cache:
        return valid_tokens_cache[token]["user_info"]
    return None
