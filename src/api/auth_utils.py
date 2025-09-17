from fastapi import HTTPException, Request, status

from ..core.simple_auth import verify_jwt_token
from .logging_config import get_main_logger

logger = get_main_logger()


def simple_auth(request: Request, require_admin: bool = True):
    """Autenticação JWT simples ou Keycloak."""
    # 🔍 LOG DETALHADO PARA DEBUG
    logger.info(" === INÍCIO DA AUTENTICAÇÃO ===")
    logger.info(f"🔍 URL: {request.url}")
    logger.info(f" Method: {request.method}")
    logger.info(f"🔍 Headers recebidos: {dict(request.headers)}")

    auth_header = request.headers.get("Authorization")
    logger.info(f"🔍 Authorization header: {auth_header}")

    if not auth_header:
        logger.error("❌ Header Authorization não encontrado")
        logger.error(f"❌ Todos os headers: {dict(request.headers)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token necessário no header Authorization: Bearer SEU_TOKEN",
        )

    if not auth_header.startswith("Bearer "):
        logger.error(f"❌ Formato inválido do header Authorization: {auth_header}")
        logger.error("❌ Formato esperado: 'Bearer <token>'")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Formato inválido. Use: Authorization: Bearer SEU_TOKEN",
        )

    token = auth_header.split()[1]
    logger.info(
        f" Token extraído: {token[:20]}...{token[-10:] if len(token) > 30 else token}"
    )
    logger.info(f"🔍 Tamanho do token: {len(token)} caracteres")
    logger.info(f" require_admin: {require_admin}")

    # 🔍 TENTAR JWT PRIMEIRO
    logger.info("🔍 Tentando validar como JWT simples...")
    jwt_payload = verify_jwt_token(token)
    if jwt_payload:
        username = jwt_payload.get("username")
        roles = jwt_payload.get("roles", [])
        logger.info(f"✅ JWT válido! Username: {username}, Roles: {roles}")

        if require_admin and "admin" not in roles:
            logger.error(f"❌ Usuário {username} não tem role admin. Roles: {roles}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Acesso negado. Role 'admin' necessário.",
            )

        logger.info(f"✅ Autenticação JWT bem-sucedida para: {username}")
        logger.info("🔍 === FIM DA AUTENTICAÇÃO (JWT) ===")
        return {
            "preferred_username": username,
            "roles": roles,
            "user_info": jwt_payload.get("user_info", {}),
        }

    # ❌ REMOVIDO: Código do Keycloak que não funciona
    # Se não for JWT, token é inválido
    logger.error("❌ Token inválido (não é JWT válido)")
    logger.error(
        f"❌ Token testado: {token[:20]}...{token[-10:] if len(token) > 30 else token}"
    )
    logger.error("🔍 === FIM DA AUTENTICAÇÃO (FALHA) ===")
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token inválido",
    )


def simple_auth_dependency(require_admin: bool = True):
    """Wrapper para usar simple_auth com Depends."""

    def dependency(request: Request):
        return simple_auth(request, require_admin)

    return dependency
