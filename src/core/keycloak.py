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
    settings = get_settings()
    try:
        logger.info("🔧 Configurando KeycloakOpenID para MT Login...")

        keycloak_openid = KeycloakOpenID(
            server_url=settings.keycloak_url,
            client_id=settings.keycloak_client_id,
            realm_name=settings.keycloak_realm,
            client_secret_key=settings.keycloak_client_secret,
            verify=settings.keycloak_verify_ssl,
        )
        logger.info("✅ KeycloakOpenID configurado com sucesso para MT Login")
        return keycloak_openid
    except Exception as e:
        logger.error(f"❌ Erro ao configurar KeycloakOpenID para MT Login: {e}")
        raise


@lru_cache(maxsize=1)
def get_jwks():
    settings = get_settings()
    url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/certs"
    try:
        resp = httpx.get(url, verify=settings.keycloak_verify_ssl)
        resp.raise_for_status()
        jwks = resp.json()
        return jwks
    except Exception as e:
        logger.error(f"❌ Erro ao obter JWKS do MT Login: {e}")
        raise


def get_public_key(token: str) -> str:
    jwks = get_jwks()
    unverified_header = jwt.get_unverified_header(token)

    for key in jwks["keys"]:
        if key["kid"] == unverified_header["kid"]:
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
        status_code=401,
        detail="Chave pública não encontrada para o token JWT do MT Login.",
    )


def verify_jwt_token(token: str) -> Dict[str, Any]:
    get_settings()
    try:
        public_key = get_public_key(token)
        payload = jwt.decode(
            token,
            public_key,
            algorithms=["RS256"],
            options={"verify_exp": True, "verify_aud": False},
        )

        if payload.get("sub"):
            logger.info(f"👤 Usuário autenticado via MT Login: {payload.get('sub')}")

        return payload
    except JWTError as e:
        logger.warning(f"⚠️ Token JWT do MT Login inválido: {e}")
        raise HTTPException(
            status_code=401, detail=f"Token JWT do MT Login inválido: {e}"
        )


def get_current_user(request: Request) -> Dict[str, Any]:
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        logger.warning("⚠️ Token JWT do MT Login não fornecido no header Authorization")
        raise HTTPException(
            status_code=401, detail="Token JWT do MT Login não fornecido."
        )

    token = auth_header.split()[1]
    return verify_jwt_token(token)


def require_roles(*roles):
    def dependency(user=Depends(get_current_user)):
        user_roles = user.get("realm_access", {}).get("roles", [])
        if not any(role in user_roles for role in roles):
            logger.info(
                json.dumps(
                    {
                        "event": "role_denied_mt_login",
                        "required_roles": roles,
                        "user_roles": user_roles,
                        "user_id": user.get("sub"),
                        "msg": "Permissão negada no MT Login.",
                    }
                )
            )
            raise HTTPException(status_code=403, detail="Permissão negada no MT Login.")
        return user

    return dependency


def get_user_info_from_mt_login(token: str) -> Dict[str, Any]:
    settings = get_settings()
    url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/userinfo"

    try:
        headers = {
            "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
            "Authorization": f"Bearer {token}",
        }

        resp = httpx.post(url, headers=headers, verify=settings.keycloak_verify_ssl)
        resp.raise_for_status()
        user_info = resp.json()

        logger.debug(f"👤 CPF: {user_info.get('cpf', 'N/A')}")
        logger.debug(f"👤 Nome: {user_info.get('name', 'N/A')}")
        logger.debug(f"📧 Email: {user_info.get('email', 'N/A')}")

        return user_info
    except Exception as e:
        logger.error(f"❌ Erro ao obter informações do usuário do MT Login: {e}")
        raise HTTPException(
            status_code=500, detail="Erro ao obter informações do usuário do MT Login"
        )


def validate_mt_login_configuration():
    settings = get_settings()
    logger.info("🔍 Validando configuração do MT Login...")

    if not settings.keycloak_url.startswith(
        (
            "https://dev.login.mt.gov.br",
            "https://hml.login.mt.gov.br",
            "https://login.mt.gov.br",
        )
    ):
        logger.warning(
            f"⚠️ URL do Keycloak pode não estar correta: {settings.keycloak_url}"
        )

    if settings.keycloak_realm != "mt-realm":
        logger.warning(
            f"⚠️ Realm do Keycloak pode não estar correto: {settings.keycloak_realm}"
        )

    if not settings.keycloak_client_id:
        logger.error("❌ Client ID do Keycloak não configurado")
        raise ValueError("Client ID do Keycloak não configurado")

    if not settings.keycloak_client_secret:
        logger.warning("⚠️ Client Secret do Keycloak não configurado")

    logger.info("✅ Configuração do MT Login validada")
    return True
