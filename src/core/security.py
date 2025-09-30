import httpx
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from ..core.config import settings
from ..core.logging_config import get_security_logger

logger = get_security_logger()
oauth2_scheme = HTTPBearer()
JWKS_CACHE = {}


async def get_jwks() -> dict:
    if "keys" in JWKS_CACHE:
        logger.info("Utilizando chaves JWKS do cache.")
        return JWKS_CACHE

    try:
        oidc_discovery_url = (
            f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/"
            ".well-known/openid-configuration"
        )
        async with httpx.AsyncClient() as client:
            logger.info(f"Buscando configurações do OpenID em: {oidc_discovery_url}")
            oidc_response = await client.get(oidc_discovery_url)
            oidc_response.raise_for_status()
            jwks_uri = oidc_response.json()["jwks_uri"]

            logger.info(f"Buscando chaves JWKS em: {jwks_uri}")
            jwks_response = await client.get(jwks_uri)
            jwks_response.raise_for_status()

            JWKS_CACHE.update(jwks_response.json())
            logger.info(
                f"✅ Chaves públicas do Keycloak do ambiente '{settings.environment}' carregadas com sucesso."
            )
            return JWKS_CACHE
    except Exception as e:
        logger.error(
            f"❌ Erro inesperado ao buscar chaves do Keycloak: {e}", exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Falha crítica ao obter chaves de autenticação do provedor.",
        )


async def validate_keycloak_token(token: str) -> dict:
    logger.info("Executando v6.0 (Solução Definitiva) da validação.")

    if not token or token.count(".") != 2:
        logger.error("Token recebido é inválido, vazio ou não tem o formato JWT.")
        raise JWTError("Formato de token inválido.")

    try:
        unverified_header = jwt.get_unverified_header(token)
        kid = unverified_header.get("kid")
        if not kid:
            logger.error("Cabeçalho 'kid' (Key ID) não encontrado no token.")
            raise JWTError("Cabeçalho 'kid' (Key ID) não encontrado no token.")

        logger.info(f"Token com kid '{kid}' recebido para validação.")
        jwks = await get_jwks()

        rsa_key = {}
        for key in jwks.get("keys", []):
            if key.get("kid") == kid:
                rsa_key = {
                    "kty": key["kty"],
                    "kid": key["kid"],
                    "use": key["use"],
                    "n": key["n"],
                    "e": key["e"],
                }
                logger.info(f"Chave RSA com kid '{kid}' encontrada no JWKS.")
                break

        if not rsa_key:
            logger.error(f"Chave pública com kid '{kid}' não encontrada no JWKS.")
            raise JWTError(f"Chave pública com kid '{kid}' não encontrada no JWKS.")

        # --- INÍCIO DA SOLUÇÃO DEFINITIVA ---
        # ETAPA 1: Decodifica o token passando 'audience="account"' para satisfazer
        # a validação da biblioteca e evitar o erro "Invalid audience".
        payload = jwt.decode(
            token,
            rsa_key,
            algorithms=["RS256"],
            issuer=f"{settings.keycloak_url}/realms/{settings.keycloak_realm}",
            audience="account",
        )
        logger.info(
            "Token decodificado com sucesso. Validando a segurança da aplicação (azp)."
        )

        # ETAPA 2: Realiza a validação de segurança REAL e necessária,
        # verificando se o token foi emitido para a nossa aplicação (o campo 'azp').
        authorized_party = payload.get("azp")
        expected_azp = settings.keycloak_audience

        if authorized_party != expected_azp:
            logger.error(
                f"❌ FALHA DE SEGURANÇA: O token não pertence a esta aplicação. Esperado: '{expected_azp}', Recebido: '{authorized_party}'."
            )
            raise JWTError(f"Parte autorizada (azp) inválida.")

        # --- FIM DA SOLUÇÃO DEFINITIVA ---

        logger.info(
            f"✅ Validação de segurança (azp) bem-sucedida para '{authorized_party}'."
        )
        logger.info(
            f"✅ Token validado com sucesso para o usuário: {payload.get('preferred_username', 'N/A')}"
        )
        return payload

    except JWTError as e:
        logger.warning(f"⚠️ Falha na validação do token do Keycloak: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token inválido ou expirado: {e}",
            headers={"WWW-Authenticate": "Bearer"},
        )

    except Exception as e:
        logger.error(
            f"❌ Erro não tratado durante a validação do token: {e}", exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ocorreu um erro interno inesperado durante a validação da autenticação.",
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(oauth2_scheme),
) -> dict:
    logger.info("Tentando obter usuário atual a partir do token.")
    if not credentials:
        logger.warning("Header de autorização não fornecido na requisição.")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Header de autorização não fornecido.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    user_info = await validate_keycloak_token(token)
    logger.info(
        f"Usuário '{user_info.get('preferred_username', 'N/A')}' autenticado com sucesso."
    )
    return user_info


# Comentário para teste
