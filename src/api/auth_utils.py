from fastapi import HTTPException, Request, status

from .logging_config import get_main_logger

logger = get_main_logger()


def simple_auth(request: Request):
    """Autenticação simplificada usando cache de tokens."""
    from .routers.auth import (
        get_user_info_from_token,
        is_token_valid,
        valid_tokens_cache,
    )

    auth_header = request.headers.get("Authorization")
    logger.debug(f"🔍 Auth header: {auth_header}")

    if not auth_header or not auth_header.startswith("Bearer "):
        logger.error("❌ Header Authorization não encontrado ou formato inválido")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token JWT necessário no header Authorization: Bearer SEU_TOKEN",
        )

    token = auth_header.split()[1]
    logger.debug(f"🔍 Token extraído: {token[:20]}...")
    logger.debug(f"🔍 Tokens no cache: {list(valid_tokens_cache.keys())}")

    if not is_token_valid(token):
        logger.error(f"❌ Token inválido ou não encontrado no cache")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido ou não validado. Use POST /api/v1/auth/validate primeiro.",
        )

    user_info = get_user_info_from_token(token)
    if not user_info:
        logger.error(f"❌ Informações do usuário não encontradas para o token")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Informações do usuário não encontradas",
        )

    cached_info = valid_tokens_cache.get(token, {})
    logger.debug(f"🔍 Cached info: {cached_info}")

    if not cached_info.get("has_admin", False):
        logger.error(f"❌ Usuário não tem role admin: {cached_info.get('roles', [])}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado. Role 'admin' necessário.",
        )

    logger.info(
        f"✅ Autenticação bem-sucedida para: {user_info.get('preferred_username')}"
    )
    return user_info
