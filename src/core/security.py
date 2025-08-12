import os
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from jose import JWTError, jwt
from passlib.context import CryptContext

from .config import settings
from .logging_config import get_security_logger

logger = get_security_logger()

ALGORITHM = "HS256"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    result = pwd_context.verify(plain_password, hashed_password)
    if not result:
        logger.warning("⚠️ Verificação de senha falhou - Senha incorreta")
    return result


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )
    to_encode.update({"exp": expire})
    to_encode.update({"jti": os.urandom(16).hex()})
    token = jwt.encode(to_encode, settings.access_token_secret_key, algorithm=ALGORITHM)
    return token


def create_refresh_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.refresh_token_expire_minutes
    )
    to_encode.update({"exp": expire})
    token = jwt.encode(
        to_encode, settings.refresh_token_secret_key, algorithm=ALGORITHM
    )
    return token


def decode_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(
            token, settings.access_token_secret_key, algorithms=[ALGORITHM]
        )
        return payload
    except JWTError as e:
        logger.warning(f"⚠️ Token de acesso inválido: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access Token inválido ou expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )


def decode_refresh_token(token: str) -> dict:
    try:
        payload = jwt.decode(
            token, settings.refresh_token_secret_key, algorithms=[ALGORITHM]
        )
        return payload
    except JWTError as e:
        logger.warning(f"⚠️ Token de refresh inválido: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh Token inválido ou expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
