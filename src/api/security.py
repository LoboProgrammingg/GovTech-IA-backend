import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from ..core.config import get_settings

settings = get_settings()

# Configuração do contexto de criptografia
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica se a senha em texto plano corresponde ao hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Gera o hash de uma senha."""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Cria um token de acesso JWT."""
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
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """Cria um token de refresh JWT."""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(
        minutes=settings.refresh_token_expire_minutes
    )
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, settings.refresh_token_secret_key, algorithm="HS256"
    )
    return encoded_jwt


def decode_access_token(token: str) -> dict:
    """Decodifica um token de acesso JWT."""
    try:
        payload = jwt.decode(
            token, settings.access_token_secret_key, algorithms=["HS256"]
        )
        return payload
    except JWTError:
        raise ValueError("Token inválido")


def decode_refresh_token(token: str) -> dict:
    """Decodifica um token de refresh JWT."""
    try:
        payload = jwt.decode(
            token, settings.refresh_token_secret_key, algorithms=["HS256"]
        )
        return payload
    except JWTError:
        raise ValueError("Token inválido")


def generate_random_token(length: int = 32) -> str:
    """Gera um token aleatório seguro."""
    return secrets.token_urlsafe(length)


def generate_api_key() -> str:
    """Gera uma chave de API segura."""
    return f"ia_markdown_{secrets.token_urlsafe(32)}"


def hash_api_key(api_key: str) -> str:
    """Gera o hash de uma chave de API."""
    return hashlib.sha256(api_key.encode()).hexdigest()


def verify_api_key(api_key: str, hashed_api_key: str) -> bool:
    """Verifica se uma chave de API corresponde ao hash."""
    return hash_api_key(api_key) == hashed_api_key
