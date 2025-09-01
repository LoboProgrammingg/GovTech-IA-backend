from datetime import datetime, timedelta
from typing import Any, Dict, Optional

import jwt
from fastapi import Depends, HTTPException, Request, status

from .config import get_settings
from .logging_config import get_security_logger

logger = get_security_logger()

settings = get_settings()

# Configuração JWT
JWT_SECRET = getattr(settings, "access_token_secret_key", "dev-secret-key-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

# Cache de tokens válidos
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
        # Decodificar token sem verificar assinatura (para obter payload)
        payload = jwt.decode(token, options={"verify_signature": False})
        
        # Verificar se é um token do Keycloak
        if "iss" not in payload or "preferred_username" not in payload:
            logger.warning("❌ Token não parece ser do Keycloak")
            return None
            
        # Verificar expiração
        if "exp" in payload:
            if datetime.utcnow() > datetime.fromtimestamp(payload["exp"]):
                logger.warning("❌ Token do Keycloak expirado")
                return None
        
        # Extrair informações do usuário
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


def get_current_user(request: Request) -> Dict[str, Any]:
    """Obtém o usuário atual baseado no token JWT ou Keycloak."""
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        logger.warning("⚠️ Token não fornecido no header Authorization")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Token não fornecido."
        )

    token = auth_header.split()[1]
    
    # Tentar validar como JWT simples primeiro
    payload = verify_jwt_token(token)
    if payload:
        logger.info(f"👤 Usuário autenticado (JWT): {payload.get('username')}")
        return payload
    
    # Tentar validar como token do Keycloak
    keycloak_payload = verify_keycloak_token(token)
    if keycloak_payload:
        logger.info(f"👤 Usuário autenticado (Keycloak): {keycloak_payload.get('username')}")
        return keycloak_payload
    
    logger.warning("⚠️ Token inválido (nem JWT nem Keycloak)")
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, 
        detail="Token inválido."
    )


def require_roles(*roles):
    """Decorator para verificar roles específicas."""
    def dependency(user=Depends(get_current_user)):
        user_roles = user.get("roles", [])
        
        for required_role in roles:
            if required_role not in user_roles:
                logger.warning(f"⚠️ Usuário {user.get('username')} não tem role: {required_role}")
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Acesso negado. Role '{required_role}' é necessária."
                )
        
        return user
    return dependency


def create_api_token(username: str, roles: list = None, user_info: dict = None) -> Dict[str, Any]:
    """Cria um token de API com informações do usuário."""
    token = create_jwt_token(username, roles, user_info)
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "username": username,
        "roles": roles or ["user"],
    }


def is_token_valid(token: str) -> bool:
    """Verifica se um token é válido."""
    return verify_jwt_token(token) is not None


def get_user_info_from_token(token: str) -> Optional[Dict[str, Any]]:
    """Obtém informações do usuário do token."""
    payload = verify_jwt_token(token)
    if payload:
        return {
            "preferred_username": payload.get("username"),
            "roles": payload.get("roles", []),
            "user_info": payload.get("user_info", {}),
        }
    return None
