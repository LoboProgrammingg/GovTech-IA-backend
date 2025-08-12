import time
from typing import Dict, Optional

import httpx
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from ...core.config import settings
from ...core.keycloak import verify_jwt_token
from ..auth_utils import create_api_token
from ..auth_utils import verify_jwt_token as verify_simple_jwt
from ..logging_config import get_auth_logger

logger = get_auth_logger()

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)

valid_tokens_cache: Dict[str, dict] = {}


class TokenRequest(BaseModel):
    username: str = Field(..., description="Nome de usuário")
    password: str = Field(..., description="Senha do usuário")
    client_id: str = Field(
        default=settings.keycloak_client_id, description="ID do cliente Keycloak"
    )
    grant_type: str = Field(default="password", description="Tipo de grant")


class APITokenRequest(BaseModel):
    username: str = Field(..., description="Nome de usuário")
    password: str = Field(..., description="Senha do usuário")
    roles: list = Field(default=["user"], description="Roles do usuário")
    user_info: dict = Field(default={}, description="Informações adicionais do usuário")


class TokenResponse(BaseModel):
    access_token: str = Field(..., description="Token de acesso JWT")
    expires_in: int = Field(..., description="Tempo de expiração em segundos")
    refresh_token: str = Field(..., description="Token de refresh")
    token_type: str = Field(..., description="Tipo do token (Bearer)")
    scope: str = Field(..., description="Escopo do token")


class APITokenResponse(BaseModel):
    access_token: str = Field(..., description="Token de acesso JWT")
    expires_in: int = Field(..., description="Tempo de expiração em segundos")
    token_type: str = Field(..., description="Tipo do token (Bearer)")
    username: str = Field(..., description="Nome do usuário")
    roles: list = Field(..., description="Roles do usuário")


class RefreshRequest(BaseModel):
    refresh_token: str = Field(..., description="Token de refresh")
    client_id: str = Field(
        default=settings.keycloak_client_id, description="ID do cliente Keycloak"
    )


class ValidateResponse(BaseModel):
    valid: bool = Field(..., description="Se o token é válido")
    user_info: Optional[dict] = Field(None, description="Informações do usuário")
    roles: Optional[list] = Field(None, description="Roles do usuário")
    message: str = Field(..., description="Mensagem descritiva")
    access_granted: bool = Field(..., description="Se o acesso foi concedido")


class ValidateRequest(BaseModel):
    token: str = Field(..., description="Token JWT para validar")


@router.post(
    "/api-token",
    summary="Criar token JWT para API",
    description="Cria um token JWT simples para uso na API (sem Keycloak).",
    response_model=APITokenResponse,
)
async def create_api_jwt_token(request: APITokenRequest):
    """Cria um token JWT simples para uso na API."""
    try:
        logger.info(f"🔑 Criando token JWT para usuário: {request.username}")

        token_data = create_api_token(
            username=request.username, roles=request.roles, user_info=request.user_info
        )

        logger.info(f"✅ Token JWT criado com sucesso para: {request.username}")

        return APITokenResponse(**token_data)

    except Exception as e:
        logger.error(f"❌ Erro ao criar token JWT: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno ao criar token: {str(e)}",
        )


@router.post(
    "/token",
    summary="Obter token JWT",
    description="Obtém um token JWT do Keycloak usando credenciais de usuário.",
    response_model=TokenResponse,
)
async def get_token(request: TokenRequest):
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
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Timeout ao conectar com Keycloak",
        )
    except Exception as e:
        logger.error(f"❌ Erro inesperado: {e}")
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
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Timeout ao conectar com Keycloak",
        )
    except Exception as e:
        logger.error(f"❌ Erro inesperado: {e}")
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
    try:
        logger.info("🔍 Validando token JWT")

        jwt_payload = verify_simple_jwt(request.token)

        if jwt_payload:
            username = jwt_payload.get("username")
            roles = jwt_payload.get("roles", [])

            valid_tokens_cache[request.token] = {
                "username": username,
                "roles": roles,
                "user_info": jwt_payload.get("user_info", {}),
                "has_admin": "admin" in roles,
                "exp": jwt_payload.get("exp"),
            }

            logger.info(f"✅ Token JWT válido para usuário: {username}")

            return ValidateResponse(
                valid=True,
                user_info={
                    "preferred_username": username,
                    "roles": roles,
                    "user_info": jwt_payload.get("user_info", {}),
                },
                roles=roles,
                message="Token JWT válido e acesso concedido",
                access_granted=True,
            )

        try:
            keycloak_payload = verify_jwt_token(request.token)

            if keycloak_payload:
                username = keycloak_payload.get("preferred_username")
                roles = keycloak_payload.get("realm_access", {}).get("roles", [])

                valid_tokens_cache[request.token] = {
                    "username": username,
                    "roles": roles,
                    "user_info": keycloak_payload,
                    "has_admin": "admin" in roles,
                    "exp": keycloak_payload.get("exp"),
                }

                logger.info(f"✅ Token Keycloak válido para usuário: {username}")

                return ValidateResponse(
                    valid=True,
                    user_info=keycloak_payload,
                    roles=roles,
                    message="Token Keycloak válido e acesso concedido",
                    access_granted=True,
                )
        except Exception as e:
            logger.warning(f"⚠️ Erro ao validar token Keycloak: {e}")

        logger.error("❌ Token inválido")
        return ValidateResponse(
            valid=False,
            message="Token inválido",
            access_granted=False,
        )

    except Exception as e:
        logger.error(f"❌ Erro ao validar token: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno ao validar token",
        )


@router.get(
    "/validate",
    summary="Validar token JWT",
    description="Valida um token JWT e retorna informações do usuário.",
    response_model=ValidateResponse,
)
async def validate_token(token: str):
    try:
        logger.info("🔍 Validando token JWT via GET")

        jwt_payload = verify_simple_jwt(token)

        if jwt_payload:
            username = jwt_payload.get("username")
            roles = jwt_payload.get("roles", [])

            logger.info(f"✅ Token JWT válido para usuário: {username}")

            return ValidateResponse(
                valid=True,
                user_info={
                    "preferred_username": username,
                    "roles": roles,
                    "user_info": jwt_payload.get("user_info", {}),
                },
                roles=roles,
                message="Token JWT válido",
                access_granted=True,
            )

        try:
            keycloak_payload = verify_jwt_token(token)

            if keycloak_payload:
                username = keycloak_payload.get("preferred_username")
                roles = keycloak_payload.get("realm_access", {}).get("roles", [])

                logger.info(f"✅ Token Keycloak válido para usuário: {username}")

                return ValidateResponse(
                    valid=True,
                    user_info=keycloak_payload,
                    roles=roles,
                    message="Token Keycloak válido",
                    access_granted=True,
                )
        except Exception as e:
            logger.warning(f"⚠️ Erro ao validar token Keycloak: {e}")

        logger.error("❌ Token inválido")
        return ValidateResponse(
            valid=False,
            message="Token inválido",
            access_granted=False,
        )

    except Exception as e:
        logger.error(f"❌ Erro ao validar token: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno ao validar token",
        )


@router.get(
    "/info",
    summary="Informações de autenticação",
    description="Retorna informações sobre como usar a autenticação na API.",
)
async def get_auth_info():
    return {
        "status": "success",
        "message": "Informações de autenticação",
        "data": {
            "auth_methods": [
                {
                    "name": "JWT Simples",
                    "description": "Token JWT criado pela API",
                    "endpoint": "POST /api/v1/auth/api-token",
                    "use_case": "Para testes e desenvolvimento",
                    "example": {
                        "username": "admin",
                        "password": "admin",
                        "roles": ["admin"],
                    },
                },
                {
                    "name": "Keycloak",
                    "description": "Token JWT do Keycloak",
                    "endpoint": "POST /api/v1/auth/token",
                    "use_case": "Para produção com SSO",
                    "example": {
                        "username": "seu_usuario",
                        "password": "sua_senha",
                        "client_id": "sistema-mti-govtech-ia",
                    },
                },
            ],
            "usage": {
                "step1": "Obtenha um token usando um dos endpoints acima",
                "step2": "Use o token no header Authorization: Bearer SEU_TOKEN",
                "step3": "Acesse os endpoints protegidos",
            },
            "protected_endpoints": [
                "GET /api/v1/pipeline-configs/",
                "GET /api/v1/pipeline-configs/{pipeline_type}",
                "POST /api/v1/pipeline-configs/",
                "PUT /api/v1/pipeline-configs/{pipeline_type}",
                "DELETE /api/v1/pipeline-configs/{pipeline_type}",
                "POST /api/v1/pipeline-configs/sync",
                "POST /api/v1/pipeline-configs/reset",
            ],
        },
    }


def is_token_valid(token: str) -> bool:
    """Verifica se um token é válido (JWT ou Keycloak)."""
    if token in valid_tokens_cache:
        cached_info = valid_tokens_cache[token]
        if cached_info.get("exp"):
            if time.time() < cached_info["exp"]:
                return True
            else:
                del valid_tokens_cache[token]
                return False
        return True

    if verify_simple_jwt(token):
        return True

    try:
        return verify_jwt_token(token) is not None
    except:
        return False


def get_user_info_from_token(token: str) -> Optional[dict]:
    """Obtém informações do usuário do token."""
    if token in valid_tokens_cache:
        cached_info = valid_tokens_cache[token]
        return {
            "preferred_username": cached_info.get("username"),
            "roles": cached_info.get("roles", []),
            "user_info": cached_info.get("user_info", {}),
        }

    jwt_payload = verify_simple_jwt(token)
    if jwt_payload:
        return {
            "preferred_username": jwt_payload.get("username"),
            "roles": jwt_payload.get("roles", []),
            "user_info": jwt_payload.get("user_info", {}),
        }

    try:
        return verify_jwt_token(token)
    except:
        return None
