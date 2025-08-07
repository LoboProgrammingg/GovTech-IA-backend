import json
from functools import lru_cache
from typing import Any, Dict

import httpx
from fastapi import Depends, HTTPException, Request
from jose import JWTError, jwt
from keycloak import KeycloakOpenID

from .config import get_settings
from .logging_config import get_keycloak_logger

logger = get_keycloak_logger()


@lru_cache(maxsize=1)
def get_keycloak_openid():
    """Retorna uma instância do KeycloakOpenID configurada."""
    settings = get_settings()
    try:
        keycloak_openid = KeycloakOpenID(
            server_url=settings.keycloak_url,
            client_id=settings.keycloak_client_id,
            realm_name=settings.keycloak_realm,
            client_secret_key=settings.keycloak_client_secret,
            verify=True,
        )
        logger.debug("✅ KeycloakOpenID configurado com sucesso")
        return keycloak_openid
    except Exception as e:
        logger.error(f"❌ Erro ao configurar KeycloakOpenID: {e}")
        raise


@lru_cache(maxsize=1)
def get_jwks():
    settings = get_settings()
    url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/certs"
    logger.debug(f"🔑 Obtendo JWKS do Keycloak: {url}")
    try:
        resp = httpx.get(url)
        resp.raise_for_status()
        jwks = resp.json()
        logger.debug("✅ JWKS obtido com sucesso do Keycloak")
        return jwks
    except Exception as e:
        logger.error(f"❌ Erro ao obter JWKS do Keycloak: {e}")
        raise


def get_public_key(token: str) -> str:
    logger.debug("🔑 Obtendo chave pública para token JWT...")
    jwks = get_jwks()
    unverified_header = jwt.get_unverified_header(token)
    logger.debug(f"🔍 Procurando chave com KID: {unverified_header.get('kid')}")

    for key in jwks["keys"]:
        if key["kid"] == unverified_header["kid"]:
            logger.debug("✅ Chave pública encontrada no JWKS")
            import base64

            n = base64.urlsafe_b64decode(key["n"] + "==")
            e = base64.urlsafe_b64decode(key["e"] + "==")

            from cryptography.hazmat.primitives import serialization
            from cryptography.hazmat.primitives.asymmetric import rsa

            public_numbers = rsa.RSAPublicNumbers(
                int.from_bytes(e, byteorder="big"), int.from_bytes(n, byteorder="big")
            )
            public_key = public_numbers.public_key()

            return public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo,
            ).decode("utf-8")

    logger.warning(
        f"⚠️ Chave pública não encontrada para KID: {unverified_header.get('kid')}"
    )
    raise HTTPException(
        status_code=401, detail="Chave pública não encontrada para o token JWT."
    )


def verify_jwt_token(token: str) -> Dict[str, Any]:
    logger.debug("🔍 Verificando token JWT...")
    get_settings()
    try:
        public_key = get_public_key(token)
        payload = jwt.decode(
            token,
            public_key,
            algorithms=["RS256"],
            options={"verify_exp": True, "verify_aud": False},
        )
        logger.debug("✅ Token JWT verificado com sucesso")
        return payload
    except JWTError as e:
        logger.warning(f"⚠️ Token JWT inválido: {e}")
        raise HTTPException(status_code=401, detail=f"Token JWT inválido: {e}")


def get_current_user(request: Request) -> Dict[str, Any]:
    logger.debug("👤 Obtendo usuário atual...")
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        logger.warning("⚠️ Token JWT não fornecido no header Authorization")
        raise HTTPException(status_code=401, detail="Token JWT não fornecido.")

    token = auth_header.split()[1]
    logger.debug("🔍 Token JWT extraído do header")
    return verify_jwt_token(token)


def require_roles(*roles):
    def dependency(user=Depends(get_current_user)):
        user_roles = user.get("realm_access", {}).get("roles", [])
        if not any(role in user_roles for role in roles):
            logger.info(
                json.dumps(
                    {
                        "event": "role_denied",
                        "required_roles": roles,
                        "user_roles": user_roles,
                        "msg": "Permissão negada.",
                    }
                )
            )
            raise HTTPException(status_code=403, detail="Permissão negada.")
        return user

    return dependency
