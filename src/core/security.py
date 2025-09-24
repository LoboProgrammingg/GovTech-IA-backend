import httpx
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from jose.utils import base64url_decode

from ..core.config import settings
from ..core.logging_config import get_security_logger

logger = get_security_logger()

# Esquema de segurança reutilizável para extrair o 'Bearer Token' do header
oauth2_scheme = HTTPBearer()

# Cache para armazenar as chaves públicas do Keycloak e evitar chamadas de rede repetidas
JWKS_CACHE = {}


async def get_jwks():
    """
    Busca as chaves públicas (JWKS) do Keycloak.
    Usa um cache simples para melhorar a performance.
    """
    if "keys" in JWKS_CACHE:
        return JWKS_CACHE

    try:
        oidc_discovery_url = (
            f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/"
            ".well-known/openid-configuration"
        )
        async with httpx.AsyncClient() as client:
            # 1. Descobre o endpoint JWKS
            oidc_response = await client.get(oidc_discovery_url)
            oidc_response.raise_for_status()
            jwks_uri = oidc_response.json()["jwks_uri"]

            # 2. Busca as chaves públicas
            jwks_response = await client.get(jwks_uri)
            jwks_response.raise_for_status()
            
            JWKS_CACHE.update(jwks_response.json())
            logger.info("✅ Chaves públicas do Keycloak carregadas e cacheadas com sucesso.")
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
    """
    Valida um token JWT do Keycloak usando as chaves públicas do realm (algoritmo RS256).
    """
    try:
        # Pega o cabeçalho do token sem verificar a assinatura para encontrar o 'kid' (Key ID)
        unverified_header = jwt.get_unverified_header(token)
        kid = unverified_header.get("kid")
        if not kid:
            raise JWTError("Cabeçalho 'kid' não encontrado no token.")

        jwks = await get_jwks()
        
        # Encontra a chave pública correta no JWKS usando o 'kid'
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

        # Decodifica e valida o token (assinatura, expiração, emissor, etc.)
        payload = jwt.decode(
            token,
            rsa_key,
            algorithms=["RS256"],
            issuer=f"{settings.keycloak_url}/realms/{settings.keycloak_realm}",
            # A audiência (audience) pode ser adicionada para uma camada extra de segurança
            # audience=settings.keycloak_client_id 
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
    """
    Dependência de segurança do FastAPI para proteger endpoints.
    Extrai o token, valida com o Keycloak e retorna as informações do usuário.
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Header de autorização não fornecido",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token = credentials.credentials
    user_info = await validate_keycloak_token(token)
    return user_info
