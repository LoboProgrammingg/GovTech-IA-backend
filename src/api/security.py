import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from ..core.config import get_settings
from .logging_config import get_security_logger

logger = get_security_logger()

settings = get_settings()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica se a senha em texto plano corresponde ao hash."""
    logger.debug("🔐 Verificando senha...")
    result = pwd_context.verify(plain_password, hashed_password)
    logger.debug(
        f"✅ Verificação de senha concluída: {'válida' if result else 'inválida'}"
    )
    return result


def get_password_hash(password: str) -> str:
    """Gera o hash de uma senha."""
    logger.debug("🔐 Gerando hash de senha...")
    hashed = pwd_context.hash(password)
    logger.debug("✅ Hash de senha gerado com sucesso")
    return hashed


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Cria um token de acesso JWT."""
    logger.debug("🔑 Criando token de acesso JWT...")
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.access_token_expire_minutes
        )
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, settings.access_token_secret_key, algorithm="HS256"
    )
    logger.debug("✅ Token de acesso JWT criado com sucesso")
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """Cria um token de refresh JWT."""
    logger.debug("🔄 Criando token de refresh JWT...")
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(
        minutes=settings.refresh_token_expire_minutes
    )
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, settings.refresh_token_secret_key, algorithm="HS256"
    )
    logger.debug("✅ Token de refresh JWT criado com sucesso")
    return encoded_jwt


def decode_access_token(token: str) -> dict:
    """Decodifica um token de acesso JWT."""
    logger.debug("🔍 Decodificando token de acesso JWT...")
    try:
        payload = jwt.decode(
            token, settings.access_token_secret_key, algorithms=["HS256"]
        )
        logger.debug("✅ Token de acesso JWT decodificado com sucesso")
        return payload
    except JWTError as e:
        logger.error(f"❌ Erro ao decodificar token de acesso: {e}")
        raise ValueError("Token inválido")


def decode_refresh_token(token: str) -> dict:
    """Decodifica um token de refresh JWT."""
    logger.debug("🔍 Decodificando token de refresh JWT...")
    try:
        payload = jwt.decode(
            token, settings.refresh_token_secret_key, algorithms=["HS256"]
        )
        logger.debug("✅ Token de refresh JWT decodificado com sucesso")
        return payload
    except JWTError as e:
        logger.error(f"❌ Erro ao decodificar token de refresh: {e}")
        raise ValueError("Token inválido")


def generate_random_token(length: int = 32) -> str:
    """Gera um token aleatório seguro."""
    logger.debug(f"🎲 Gerando token aleatório de {length} caracteres...")
    token = secrets.token_urlsafe(length)
    logger.debug("✅ Token aleatório gerado com sucesso")
    return token


def generate_api_key() -> str:
    """Gera uma chave de API segura."""
    logger.debug("🔑 Gerando chave de API...")
    api_key = f"ia_markdown_{secrets.token_urlsafe(32)}"
    logger.debug("✅ Chave de API gerada com sucesso")
    return api_key


def hash_api_key(api_key: str) -> str:
    """Gera o hash de uma chave de API."""
    logger.debug("🔐 Gerando hash da chave de API...")
    hashed = hashlib.sha256(api_key.encode()).hexdigest()
    logger.debug("✅ Hash da chave de API gerado com sucesso")
    return hashed


def verify_api_key(api_key: str, hashed_api_key: str) -> bool:
    """Verifica se uma chave de API corresponde ao hash."""
    logger.debug("🔍 Verificando chave de API...")
    result = hash_api_key(api_key) == hashed_api_key
    logger.debug(
        f"✅ Verificação de chave de API concluída: {'válida' if result else 'inválida'}"
    )
    return result
