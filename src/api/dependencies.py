from functools import lru_cache

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from ..ai.pipeline.handler import create_pipeline_with_separated_vectorstores
from ..core import security
from .database import SessionLocal

http_bearer_scheme = HTTPBearer(
    description="Insira o seu Access Token JWT aqui, prefixado com 'Bearer '."
)


@lru_cache(maxsize=1)
def get_pipeline_multi_vs():
    try:
        print("🔧 Carregando o pipeline...")
        pipeline = create_pipeline_with_separated_vectorstores()
        print("✅ Pipeline carregado com sucesso.")
        return pipeline
    except Exception as e:
        print(f"❌ Erro crítico ao carregar o pipeline: {e}")
        raise RuntimeError(f"Não foi possível inicializar o pipeline: {e}") from e


def get_pipeline_with_web_search(
    use_web_search: bool = False, use_reflection: bool = False
):
    """
    Retorna um pipeline configurado com ou sem busca na web e reflexão.
    Não usa cache para permitir diferentes configurações.
    """
    try:
        print(
            f"🔧 Carregando pipeline com busca na web: {use_web_search} e reflexão: {use_reflection}"
        )
        print(f"🔍 DEBUG: Parâmetro use_web_search recebido: {use_web_search}")
        print(f"🔍 DEBUG: Parâmetro use_reflection recebido: {use_reflection}")
        print(f"🔍 DEBUG: Tipo do parâmetro use_web_search: {type(use_web_search)}")
        print(f"🔍 DEBUG: Tipo do parâmetro use_reflection: {type(use_reflection)}")
        print(f"🔍 DEBUG: Valor booleano use_web_search: {bool(use_web_search)}")
        print(f"🔍 DEBUG: Valor booleano use_reflection: {bool(use_reflection)}")

        pipeline = create_pipeline_with_separated_vectorstores(
            use_web_search=use_web_search, use_reflection=use_reflection
        )
        print(
            f"✅ Pipeline carregado com sucesso. use_web_search: {use_web_search}, use_reflection: {use_reflection}"
        )
        return pipeline
    except Exception as e:
        print(f"❌ Erro crítico ao carregar o pipeline: {e}")
        raise RuntimeError(f"Não foi possível inicializar o pipeline: {e}") from e


def get_active_pipeline(use_web_search: bool = False, use_reflection: bool = False):
    """
    Dependência para obter o pipeline ativo com suporte opcional à busca na web e reflexão.
    """
    return get_pipeline_with_web_search(use_web_search, use_reflection)


async def get_db() -> AsyncSession:
    """Dependência para obter uma sessão do banco de dados."""
    async with SessionLocal() as session:
        yield session


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(http_bearer_scheme),
) -> dict:
    """
    Dependência para obter o usuário atual via JWT.
    """
    try:
        token = credentials.credentials
        payload = security.decode_jwt_token(token)
        return payload
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido ou expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )


def require_roles(*required_roles: str):
    """
    Decorator para verificar roles específicas do usuário.
    """

    def role_checker(user: dict = Depends(get_current_user)):
        user_roles = user.get("realm_access", {}).get("roles", [])
        if not any(role in user_roles for role in required_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Acesso negado. Roles necessárias: " + ", ".join(required_roles),
            )
        return user

    return role_checker
