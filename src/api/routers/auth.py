from typing import Dict, Optional

import requests
from fastapi import APIRouter, Header, HTTPException, status
from pydantic import BaseModel, Field

from ...core.config import get_settings
from ...core.simple_auth import (
    create_api_token,
    verify_jwt_token,
)
from ..logging_config import get_auth_logger

logger = get_auth_logger()
settings = get_settings()


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


valid_tokens_cache: Dict[str, dict] = {}


class APITokenRequest(BaseModel):
    username: str = Field(..., description="Nome de usuário")
    password: str = Field(..., description="Senha do usuário")
    roles: list = Field(default=["user"], description="Roles do usuário")
    user_info: dict = Field(default={}, description="Informações adicionais do usuário")


class APITokenResponse(BaseModel):
    access_token: str = Field(..., description="Token de acesso JWT")
    expires_in: int = Field(..., description="Tempo de expiração em segundos")
    token_type: str = Field(..., description="Tipo do token (Bearer)")
    username: str = Field(..., description="Nome do usuário")
    roles: list = Field(..., description="Roles do usuário")


class ValidateResponse(BaseModel):
    valid: bool = Field(..., description="Se o token é válido")
    user_info: Optional[dict] = Field(None, description="Informações do usuário")
    roles: Optional[list] = Field(None, description="Roles do usuário")
    message: str = Field(..., description="Mensagem descritiva")
    access_granted: bool = Field(..., description="Se o acesso foi concedido")


class ValidateRequest(BaseModel):
    token: str = Field(..., description="Token JWT para validar")


class KeycloakTokenExchangeRequest(BaseModel):
    keycloak_token: str = Field(
        ..., description="Token do Keycloak para trocar por JWT interno"
    )


class KeycloakTokenExchangeResponse(BaseModel):
    access_token: str = Field(..., description="Token JWT interno")
    expires_in: int = Field(..., description="Tempo de expiração em segundos")
    token_type: str = Field(..., description="Tipo do token (Bearer)")
    username: str = Field(..., description="Nome do usuário")
    roles: list = Field(..., description="Roles do usuário")
    user_info: dict = Field(..., description="Informações do usuário do Keycloak")


@router.post(
    "/api-token",
    summary="Criar token JWT para API",
    description="Cria um token JWT simples para uso na API.",
    response_model=APITokenResponse,
)
async def create_api_jwt_token(request: APITokenRequest):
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


async def validate_keycloak_token(token: str) -> Optional[dict]:
    try:
        logger.info("🔍 Validando token do Keycloak...")

        keycloak_url = settings.keycloak_url
        keycloak_realm = settings.keycloak_realm

        userinfo_url = (
            f"{keycloak_url}/realms/{keycloak_realm}/protocol/openid-connect/userinfo"
        )

        logger.info(f"🔍 Validando token no Keycloak: {userinfo_url}")

        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }

        response = requests.get(userinfo_url, headers=headers, timeout=10)

        if response.status_code == 200:
            user_info = response.json()
            logger.info(
                f"✅ Token do Keycloak válido para usuário: {user_info.get('preferred_username')}"
            )

            return {
                "username": user_info.get("preferred_username"),
                "preferred_username": user_info.get("preferred_username"),
                "email": user_info.get("email"),
                "name": user_info.get("name"),
                "roles": ["user"],
                "sub": user_info.get("sub"),
                "iss": user_info.get("iss"),
                "keycloak_info": user_info,
            }
        else:
            logger.warning(f"❌ Token do Keycloak inválido: {response.status_code}")
            logger.warning(f"❌ Resposta do Keycloak: {response.text}")
            return None

    except Exception as e:
        logger.error(f"❌ Erro ao validar token do Keycloak: {e}")
        return None


@router.post(
    "/keycloak-exchange",
    summary="Trocar token Keycloak por JWT interno",
    description="Aceita um token do Keycloak e retorna um token JWT interno para uso na API.",
    response_model=KeycloakTokenExchangeResponse,
)
async def exchange_keycloak_token(request: KeycloakTokenExchangeRequest):
    try:
        logger.info("🔄 Iniciando troca de token Keycloak por JWT interno...")

        keycloak_user_info = await validate_keycloak_token(request.keycloak_token)

        if not keycloak_user_info:
            logger.error("❌ Token do Keycloak inválido")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token do Keycloak inválido ou expirado",
            )

        username = keycloak_user_info.get("preferred_username", "user")
        email = keycloak_user_info.get("email", "")
        name = keycloak_user_info.get("name", "")

        roles = ["user"]
        if "admin" in keycloak_user_info.get("roles", []):
            roles.append("admin")

        user_info = {
            "email": email,
            "name": name,
            "keycloak_sub": keycloak_user_info.get("sub"),
            "keycloak_info": keycloak_user_info,
        }

        logger.info(f"🔑 Criando token JWT interno para usuário: {username}")
        token_data = create_api_token(
            username=username, roles=roles, user_info=user_info
        )

        logger.info(f"✅ Token JWT interno criado com sucesso para: {username}")

        return KeycloakTokenExchangeResponse(**token_data, user_info=keycloak_user_info)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao trocar token: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno ao trocar token: {str(e)}",
        )


@router.post(
    "/validate",
    response_model=ValidateResponse,
    summary="Validar token JWT",
    description="Valida um token JWT e retorna informações do usuário.",
)
async def validate_token(request: ValidateRequest):
    try:
        logger.info("🔍 Validando token JWT")

        jwt_payload = verify_jwt_token(request.token)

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
                user_info=jwt_payload,
                roles=roles,
                message="Token JWT válido e acesso concedido",
                access_granted=True,
            )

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


@router.post(
    "/validate-hybrid",
    summary="Validar token híbrido (Keycloak ou JWT)",
    description="Valida tanto tokens do Keycloak quanto tokens JWT internos.",
    response_model=ValidateResponse,
)
async def validate_hybrid_token(authorization: str = Header(None)):
    try:
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Header Authorization não encontrado ou formato inválido",
            )

        token = authorization.split(" ")[1]
        logger.info("🔍 Validando token híbrido...")

        jwt_payload = verify_jwt_token(token)
        if jwt_payload:
            username = jwt_payload.get("username")
            roles = jwt_payload.get("roles", [])

            logger.info(f"✅ Token JWT interno válido para usuário: {username}")

            return ValidateResponse(
                valid=True,
                user_info=jwt_payload,
                roles=roles,
                message="Token JWT interno válido",
                access_granted=True,
            )

        keycloak_user_info = await validate_keycloak_token(token)
        if keycloak_user_info:
            username = keycloak_user_info.get("preferred_username", "user")
            roles = ["user"]

            logger.info(f"✅ Token do Keycloak válido para usuário: {username}")

            return ValidateResponse(
                valid=True,
                user_info={"username": username, "keycloak_info": keycloak_user_info},
                roles=roles,
                message="Token do Keycloak válido",
                access_granted=True,
            )

        logger.error("❌ Token inválido (nem JWT interno nem Keycloak)")
        return ValidateResponse(
            valid=False,
            message="Token inválido",
            access_granted=False,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao validar token híbrido: {e}")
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
async def validate_token_get(token: str):
    try:
        logger.info("🔍 Validando token JWT via GET")

        jwt_payload = verify_jwt_token(token)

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
        "auth_type": "JWT Simple",
        "description": "Autenticação JWT simples para a API",
        "endpoints": {
            "create_token": {
                "method": "POST",
                "url": "/api/v1/auth/api-token",
                "description": "Criar token JWT",
            },
            "validate_token": {
                "method": "POST",
                "url": "/api/v1/auth/validate",
                "description": "Validar token JWT",
            },
            "validate_token_get": {
                "method": "GET",
                "url": "/api/v1/auth/validate?token=<token>",
                "description": "Validar token JWT via GET",
            },
        },
        "usage": {
            "header_format": "Authorization: Bearer <token>",
            "example_request": {
                "username": "usuario_exemplo",
                "roles": ["user", "admin"],
                "user_info": {
                    "name": "Nome do Usuário",
                    "email": "usuario@exemplo.com",
                },
            },
        },
    }
