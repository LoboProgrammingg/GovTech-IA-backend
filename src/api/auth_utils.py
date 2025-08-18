from datetime import datetime, timedelta
from typing import Any, Dict, Optional

import jwt
from fastapi import HTTPException, Request, status

from ..core.config import settings
from .logging_config import get_main_logger

logger = get_main_logger()

JWT_SECRET = getattr(settings, "access_token_secret_key", "dev-secret-key-change-in-production")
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


def verify_keycloak_token(token: str) -> Optional[Dict[str, Any]]:
    """Verifica um token do Keycloak (MT Login)."""
    try:
        payload = jwt.decode(token, options={"verify_signature": False})
        
        if "iss" not in payload or "preferred_username" not in payload:
            logger.warning("❌ Token não parece ser do Keycloak")
            return None
            
        if "exp" in payload:
            if datetime.utcnow() > datetime.fromtimestamp(payload["exp"]):
                logger.warning("❌ Token do Keycloak expirado")
                return None
        
        user_info = {
            "username": payload.get("preferred_username"),
            "email": payload.get("email"),
            "name": payload.get("name"),
            "roles": payload.get("realm_access", {}).get("roles", []),
            "sub": payload.get("sub"),
            "iss": payload.get("iss")
        }
        
        logger.info(f"✅ Token do Keycloak válido para: {user_info['username']}")
        return user_info
        
    except jwt.InvalidTokenError as e:
        logger.warning(f"❌ Token do Keycloak inválido: {e}")
        return None
    except Exception as e:
        logger.error(f"❌ Erro ao verificar token do Keycloak: {e}")
        return None


def simple_auth(request: Request, require_admin: bool = True):
    """Autenticação JWT simples ou Keycloak."""
    auth_header = request.headers.get("Authorization")

    if not auth_header or not auth_header.startswith("Bearer "):
        logger.error("❌ Header Authorization não encontrado ou formato inválido")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token necessário no header Authorization: Bearer SEU_TOKEN",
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

    keycloak_payload = verify_keycloak_token(token)
    if keycloak_payload:
        username = keycloak_payload.get("username")
        roles = keycloak_payload.get("roles", [])

        if require_admin and "admin" not in roles:
            logger.error(f"❌ Usuário não tem role admin: {roles}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Acesso negado. Role 'admin' necessário.",
            )

        logger.info(f"✅ Autenticação Keycloak bem-sucedida para: {username}")
        return {
            "preferred_username": username,
            "roles": roles,
            "user_info": {
                "name": keycloak_payload.get("name"),
                "email": keycloak_payload.get("email"),
                "sub": keycloak_payload.get("sub")
            },
        }

    logger.error("❌ Token inválido (nem JWT nem Keycloak)")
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
        "expires_in": JWT_EXPIRATION_HOURS * 3600,
        "username": username,
        "roles": roles or ["user"],
    }


def is_token_valid(token: str) -> bool:
    """Verifica se um token é válido (JWT)."""
    if verify_jwt_token(token):
        return True

    return False


def get_user_info_from_token(token: str) -> Optional[Dict[str, Any]]:
    """Obtém informações do usuário do token (JWT)."""
    jwt_payload = verify_jwt_token(token)
    if jwt_payload:
        return {
            "preferred_username": jwt_payload.get("username"),
            "roles": jwt_payload.get("roles", []),
            "user_info": jwt_payload.get("user_info", {}),
        }

    return None
