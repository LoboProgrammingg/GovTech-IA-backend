import json

import httpx
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from ..core.config import settings
from ..core.logging_config import get_security_logger

logger = get_security_logger()

oauth2_scheme = HTTPBearer()

JWKS_CACHE = {}

HMG_STATIC_JWKS_JSON = """
{"keys":[{"kid":"9g3ewYSXLmIQYzek0bizyy8hMVE3osCbCOcPlW6dxBA","kty":"RSA","alg":"RS256","use":"sig","n":"scn9kcLWtfnubxu3r0SPB5DJED-RL6UviBu_xx5EeKy67cTlrxeULtdk57unyKFvWOZ_3c_9c9HHMCtOHR4gU4i7KGgG60FfGYOG0BYls9G79Jz5-CNx59bUUpM9W5rpbXFldvUrb9IE51prId6MtMjSKisxCJfKAYEkGrMPS7jIQ_BRhEOhPTSxZqmLXKz07UxqaWlXergVMOX2cn-DE6sturAapibogZVvFf_KDMm0qAllITfVVRT0mVBW5OEL_aiMyt-30kUSY37aR-Gf5ojSFaQwCbJtLxAmo1SHTvrbnue_xJiGTmX-Zrpxyr3Mx_nbpREtrhNZKTDUYqjdDw","e":"AQAB","x5c":["MIICnzCCAYcCBgFpWdQaEjANBgkqhkiG9w0BAQsFADATMREwDwYDVQQDDAhtdC1yZWFsbTAeFw0xOTAzMDcyMDIyNDZaFw0yOTAzMDcyMDI0MjZaMBMxETAPBgNVBAMMCG10LXJlYWxtMIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAscn9kcLWtfnubxu3r0SPB5DJED+RL6UviBu/xx5EeKy67cTlrxeULtdk57unyKFvWOZ/3c/9c9HHMCtOHR4gU4i7KGgG60FfGYOG0BYls9G79Jz5+CNx59bUUpM9W5rpbXFldvUrb9IE51prId6MtMjSKisxCJfKAYEkGrMPS7jIQ/BRhEOhPTSxZqmLXKz07UxqaWlXergVMOX2cn+DE6sturAapibogZVvFf/KDMm0qAllITfVVRT0mVBW5OEL/aiMyt+30kUSY37aR+Gf5ojSFaQwCbJtLxAmo1SHTvrbnue/xJiGTmX+Zrpxyr3Mx/nbpREtrhNZKTDUYqjdDwIDAQABMA0GCSqGSIb3DQEBCwUAA4IBAQCEmi/R14BanvBfW8QxlJ7SfKXEyGhFc9aoCcJM5KjSnqVaSd0d7Dpd6ZxfoGybnDp1FvofGAM3Xx5/URPHxZ471Sv2vn1R+mEkjn8DDyaOGkx6Yt6Qb2nH0pKp2L2v673yJafOpiNeODJ/TclMC+kRNj0nGoJuTBzwfND0h8JGh++dZeGKBGvFEHp+FW5VLqbQdNjaTfOMYzV5nX5ndCNF9jWYgdSHUh5tbS6dqxLCetXXVgLkaR8WFwn4oepasfnKGV9bI9pHTdqa02M/s0wcmi7fNFAZer+VkQbTPy/h2gVYFiqjZIqettbJPFn2KsHoniQWHfBhYu2ePvto5fEV"],"x5t":"pvWHQYd7FbIhYQxpWhl-A1hIjBE","x5t#S256":"ZaUeIkg4u2qvmsiQA5jOVofa58pWyoKm6qypKrLVy8k"}]}
"""


async def get_jwks() -> dict:
    if settings.environment and settings.environment.lower() in [
        "staging",
        "homolog",
        "hmg",
    ]:
        logger.info("Usando chaves JWKS estáticas hardcoded (modo HMG).")
        try:
            if "keys" not in JWKS_CACHE:
                JWKS_CACHE.update(json.loads(HMG_STATIC_JWKS_JSON))
            return JWKS_CACHE
        except json.JSONDecodeError:
            logger.error(
                "Falha ao decodificar HMG_STATIC_JWKS_JSON. Não é um JSON válido."
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Configuração de chaves de segurança estáticas inválida no código.",
            )

    if "keys" in JWKS_CACHE:
        return JWKS_CACHE

    try:
        oidc_discovery_url = (
            f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/"
            ".well-known/openid-configuration"
        )
        async with httpx.AsyncClient() as client:
            oidc_response = await client.get(oidc_discovery_url)
            oidc_response.raise_for_status()
            jwks_uri = oidc_response.json()["jwks_uri"]

            jwks_response = await client.get(jwks_uri)
            jwks_response.raise_for_status()

            JWKS_CACHE.update(jwks_response.json())
            logger.info(
                "✅ Chaves públicas do Keycloak carregadas via rede e cacheadas com sucesso."
            )
            return JWKS_CACHE
    except httpx.RequestError as e:
        logger.error(f"❌ Erro de rede ao buscar chaves do Keycloak: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Não foi possível conectar ao servidor de autenticação para buscar as chaves.",
        )
    except Exception as e:
        logger.error(f"❌ Erro inesperado ao processar chaves do Keycloak: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao processar as chaves de autenticação.",
        )


async def validate_keycloak_token(token: str) -> dict:
    try:
        unverified_header = jwt.get_unverified_header(token)
        kid = unverified_header.get("kid")
        if not kid:
            raise JWTError("Cabeçalho 'kid' não encontrado no token.")

        jwks = await get_jwks()

        rsa_key = {}
        for key in jwks["keys"]:
            if key["kid"] == kid:
                rsa_key = {
                    "kty": key["kty"],
                    "kid": key["kid"],
                    "use": key["use"],
                    "n": key["n"],
                    "e": key["e"],
                }
                break

        if not rsa_key:
            raise JWTError(f"Chave pública com kid '{kid}' não encontrada no JWKS.")

        payload = jwt.decode(
            token,
            rsa_key,
            algorithms=["RS256"],
            issuer=f"{settings.keycloak_url}/realms/{settings.keycloak_realm}",
            audience=settings.keycloak_audience,
        )
        return payload

    except JWTError as e:
        logger.warning(f"⚠️ Falha na validação do token do Keycloak: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token inválido ou expirado: {e}",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(oauth2_scheme),
) -> dict:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Header de autorização não fornecido",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    user_info = await validate_keycloak_token(token)
    return user_info
