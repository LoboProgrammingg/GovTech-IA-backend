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
    except httpx.RequestError as e:
        logger.error(f"❌ ERRO DE REDE ao buscar chaves do Keycloak: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="CRÍTICO: Não foi possível conectar ao servidor de autenticação. Verifique a conectividade de rede do backend.",
        )
    except Exception as e:
        logger.error(f"❌ Erro inesperado ao processar chaves do Keycloak: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao processar as chaves de autenticação.",
        )


async def validate_keycloak_token(token: str) -> dict:
    logger.info("Executando v2.1 da validação com log do token recebido.")
    
    logger.info(f"Token recebido para validação: '{token}'")
    if not token or token.count('.') != 2:
        logger.error("O token recebido é inválido, vazio ou não tem o formato JWT (header.payload.signature).")
        raise JWTError("Formato de token inválido.")

    logger.info("Iniciando validação do token Keycloak.")
    try:
        unverified_header = jwt.get_unverified_header(token)
        kid = unverified_header.get("kid")
        if not kid:
            logger.error("Cabeçalho 'kid' (Key ID) não encontrado no token.")
            raise JWTError("Cabeçalho 'kid' (Key ID) não encontrado no token.")
        
        logger.info(f"Token com kid '{kid}' recebido para validação.")

        jwks = await get_jwks()

        if "keys" not in jwks or not isinstance(jwks["keys"], list):
            logger.error(f"❌ Resposta JWKS inválida ou mal formatada recebida do Keycloak: {jwks}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Resposta do servidor de autenticação é inválida.",
            )

        rsa_key = {}
        for key in jwks["keys"]:
            if key.get("kid") == kid:
                rsa_key = {
                    "kty": key.get("kty"),
                    "kid": key.get("kid"),
                    "use": key.get("use"),
                    "n": key.get("n"),
                    "e": key.get("e"),
                }
                logger.info(f"Chave RSA com kid '{kid}' encontrada no JWKS.")
                break

        if not rsa_key:
            logger.warning(f"Chave com kid '{kid}' não encontrada. Forçando atualização do cache JWKS.")
            JWKS_CACHE.clear()
            jwks = await get_jwks()
            for key in jwks.get("keys", []):
                if key.get("kid") == kid:
                    rsa_key = {"kty": key.get("kty"), "kid": key.get("kid"), "use": key.get("use"), "n": key.get("n"), "e": key.get("e")}
                    logger.info(f"Chave RSA com kid '{kid}' encontrada após atualização do cache.")
                    break
            
            if not rsa_key:
                logger.error(f"Chave pública com kid '{kid}' não encontrada no JWKS mesmo após atualização do cache.")
                raise JWTError(f"Chave pública com kid '{kid}' não encontrada no JWKS mesmo após atualização do cache.")
        
        payload = jwt.decode(
            token,
            rsa_key,
            algorithms=["RS256"],
            issuer=f"{settings.keycloak_url}/realms/{settings.keycloak_realm}",
        )
        logger.info("Token decodificado. Validando manualmente a parte autorizada (azp).")

        authorized_party = payload.get("azp")
        expected_audience = settings.keycloak_audience

        if authorized_party != expected_audience:
            logger.error(f"❌ Falha na validação do 'azp'. Esperado: '{expected_audience}', Recebido no token: '{authorized_party}'.")
            raise JWTError(f"Parte autorizada (azp) inválida. O token não foi emitido para esta aplicação.")
        
        logger.info(f"✅ Validação da parte autorizada (azp) bem-sucedida para '{authorized_party}'.")

        logger.info(f"✅ Token validado com sucesso para o usuário: {payload.get('preferred_username', 'N/A')}")
        return payload

    except JWTError as e:
        logger.warning(f"⚠️ Falha na validação do token do Keycloak: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token inválido ou expirado: {e}",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    except Exception as e:
        logger.error(f"❌ Erro não tratado durante a validação do token: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ocorreu um erro interno inesperado durante a validação da autenticação.",
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(oauth2_scheme),
) -> dict:
    logger.info("Tentando obter usuário atual a partir do token.")
    if credentials is None:
        logger.warning("Header de autorização não fornecido na requisição.")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Header de autorização não fornecido.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    user_info = await validate_keycloak_token(token)
    logger.info(f"Usuário '{user_info.get('preferred_username', 'N/A')}' autenticado com sucesso.")
    return user_info

