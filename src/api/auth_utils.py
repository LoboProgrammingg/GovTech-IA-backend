from datetime import datetime, timedelta
from typing import Any, Dict, Optional

import jwt
from fastapi import HTTPException, Request, status

from ..core.config import settings
from .logging_config import get_main_logger

logger = get_main_logger()

JWT_SECRET = getattr(settings, "jwt_secret", "sua-chave-secreta-muito-segura-aqui")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

valid_tokens_cache: Dict[str, dict] = {}


def create_jwt_token(username: str, roles: list = None, user_info: dict = None) -> str:
    """Cria um token JWT simples."""
    if roles is None:
        roles = ["user"]

    payload = {
        "sub": username,
        "username": username,
        "roles": roles,
        "user_info": user_info or {},
        "exp": datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS),
        "iat": datetime.utcnow(),
        "type": "api_jwt",
    }

    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

    valid_tokens_cache[token] = {
        "username": username,
        "roles": roles,
        "user_info": user_info or {},
        "has_admin": "admin" in roles,
        "exp": payload["exp"],
    }

    logger.info(f"✅ Token JWT criado para usuário: {username}")
    return token


def verify_jwt_token(token: str) -> Optional[Dict[str, Any]]:
    """Verifica um token JWT."""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])

        if datetime.utcnow() > datetime.fromtimestamp(payload["exp"]):
            logger.warning(f"❌ Token expirado para usuário: {payload.get('username')}")
            return None

        return payload

    except jwt.ExpiredSignatureError:
        logger.warning("❌ Token JWT expirado")
        return None
    except jwt.InvalidTokenError as e:
        logger.warning(f"❌ Token JWT inválido: {e}")
        return None
    except Exception as e:
        logger.error(f"❌ Erro ao verificar token JWT: {e}")
        return None


def simple_auth(request: Request, require_admin: bool = True):
    """Autenticação que aceita tanto JWT simples quanto Keycloak."""
    auth_header = request.headers.get("Authorization")

    if not auth_header or not auth_header.startswith("Bearer "):
        logger.error("❌ Header Authorization não encontrado ou formato inválido")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token JWT necessário no header Authorization: Bearer SEU_TOKEN",
        )

    token = auth_header.split()[1]

    jwt_payload = verify_jwt_token(token)

    if jwt_payload:
        username = jwt_payload.get("username")
        roles = jwt_payload.get("roles", [])

        if require_admin and "admin" not in roles:
            logger.error(f"❌ Usuário não tem role admin: {roles}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Acesso negado. Role 'admin' necessário.",
            )

        logger.info(f"✅ Autenticação JWT bem-sucedida para: {username}")
        return {
            "preferred_username": username,
            "roles": roles,
            "user_info": jwt_payload.get("user_info", {}),
        }

    try:
        from .routers.auth import get_user_info_from_token, is_token_valid

        if is_token_valid(token):
            user_info = get_user_info_from_token(token)
            if not user_info:
                logger.error("❌ Informações do usuário não encontradas para o token")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Informações do usuário não encontradas",
                )

            cached_info = valid_tokens_cache.get(token, {})

            if require_admin and not cached_info.get("has_admin", False):
                logger.error(
                    f"❌ Usuário não tem role admin: {cached_info.get('roles', [])}"
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Acesso negado. Role 'admin' necessário.",
                )

            logger.info(
                f"✅ Autenticação Keycloak bem-sucedida para: {user_info.get('preferred_username')}"
            )
            return user_info
        else:
            logger.error("❌ Token inválido ou não encontrado no cache")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token inválido ou não validado. Use POST /api/v1/auth/validate primeiro.",
            )

    except ImportError:
        logger.error("❌ Token inválido e Keycloak não disponível")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
        )


def create_api_token(
    username: str, roles: list = None, user_info: dict = None
) -> Dict[str, Any]:
    """Cria um token JWT para uso na API."""
    token = create_jwt_token(username, roles, user_info)

    return {
        "access_token": token,
        "token_type": "Bearer",
        "expires_in": JWT_EXPIRATION_HOURS * 3600,  # em segundos
        "username": username,
        "roles": roles or ["user"],
    }


def is_token_valid(token: str) -> bool:
    """Verifica se um token é válido (JWT ou Keycloak)."""
    if verify_jwt_token(token):
        return True

    try:
        from .routers.auth import is_token_valid as keycloak_is_valid

        return keycloak_is_valid(token)
    except ImportError:
        return False


def get_user_info_from_token(token: str) -> Optional[Dict[str, Any]]:
    """Obtém informações do usuário do token (JWT ou Keycloak)."""
    jwt_payload = verify_jwt_token(token)
    if jwt_payload:
        return {
            "preferred_username": jwt_payload.get("username"),
            "roles": jwt_payload.get("roles", []),
            "user_info": jwt_payload.get("user_info", {}),
        }

    try:
        from .routers.auth import get_user_info_from_token as keycloak_get_user_info

        return keycloak_get_user_info(token)
    except ImportError:
        return None
