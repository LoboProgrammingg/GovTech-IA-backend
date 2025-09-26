import httpx
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from ..core.config import settings
from ..core.logging_config import get_security_logger

logger = get_security_logger()

oauth2_scheme = HTTPBearer()

# Cache em memória para as chaves públicas do Keycloak
JWKS_CACHE = {}


async def get_jwks() -> dict:
    """
    Busca e armazena em cache as chaves públicas (JWKS) do Keycloak.
    A função é robusta contra erros de rede.
    """
    if "keys" in JWKS_CACHE:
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
    """
    Valida um token JWT do Keycloak, tratando todos os erros esperados e inesperados.
    Esta função é o núcleo da lógica de segurança.
    """
    try:
        unverified_header = jwt.get_unverified_header(token)
        kid = unverified_header.get("kid")
        if not kid:
            raise JWTError("Cabeçalho 'kid' (Key ID) não encontrado no token.")

        jwks = await get_jwks()

        # >>>>> MELHORIA 1: Validação da estrutura do JWKS para evitar KeyErrors <<<<<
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
                break

        # >>>>> MELHORIA 2: Lógica para auto-correção de cache de chaves (Key Rotation) <<<<<
        if not rsa_key:
            logger.warning(f"Chave com kid '{kid}' não encontrada. Forçando atualização do cache JWKS.")
            JWKS_CACHE.clear()
            jwks = await get_jwks() # Busca as chaves novamente
            for key in jwks.get("keys", []):
                if key.get("kid") == kid:
                    rsa_key = { "kty": key.get("kty"), "kid": key.get("kid"), "use": key.get("use"), "n": key.get("n"), "e": key.get("e") }
                    break
            
            if not rsa_key:
                raise JWTError(f"Chave pública com kid '{kid}' não encontrada no JWKS mesmo após atualização do cache.")

        payload = jwt.decode(
            token,
            rsa_key,
            algorithms=["RS256"],
            issuer=f"{settings.keycloak_url}/realms/{settings.keycloak_realm}",
            audience=settings.keycloak_audience,
        )
        return payload

    except JWTError as e:
        # Erros esperados de JWT (expirado, assinatura inválida, etc)
        logger.warning(f"⚠️ Falha na validação do token do Keycloak: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token inválido ou expirado: {e}",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # >>>>> CORREÇÃO PRINCIPAL: Captura de qualquer outra exceção para eliminar o erro 500 <<<<<
    except Exception as e:
        # Captura qualquer outra exceção inesperada (KeyError, TypeError, etc.)
        logger.error(f"❌ Erro não tratado durante a validação do token: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ocorreu um erro interno inesperado durante a validação da autenticação.",
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(oauth2_scheme),
) -> dict:
    """
    Dependência FastAPI para ser usada em rotas protegidas.
    Extrai o token e retorna o payload do usuário validado.
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Header de autorização não fornecido.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    user_info = await validate_keycloak_token(token)
    return user_info