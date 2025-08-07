from functools import lru_cache
from typing import Optional

from dotenv import find_dotenv, load_dotenv
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings

from .logging_config import get_config_logger

logger = get_config_logger()

_ = load_dotenv(find_dotenv())


class Settings(BaseSettings):
    app_name: str = Field("IA-MARKDOWN API", env="APP_NAME")
    app_version: str = Field("1.0.0", env="APP_VERSION")
    environment: str = Field("development", env="ENVIRONMENT")
    debug: bool = Field(False, env="DEBUG")

    host: str = Field("0.0.0.0", env="HOST")
    port: int = Field(8000, env="PORT")
    reload: bool = Field(True, env="RELOAD")

    access_token_secret_key: str = Field(..., env="ACCESS_TOKEN_SECRET_KEY")
    refresh_token_secret_key: str = Field(..., env="REFRESH_TOKEN_SECRET_KEY")
    access_token_expire_minutes: int = Field(30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_minutes: int = Field(10080, env="REFRESH_TOKEN_EXPIRE_MINUTES")
    secret_key: str = Field(..., env="SECRET_KEY")

    database_url: str = Field(..., env="DATABASE_URL")

    gemini_api_key: Optional[str] = Field(None, env="GEMINI_API_KEY")
    openai_api_key: Optional[str] = Field(None, env="OPENAI_API_KEY")
    vertexai_project: Optional[str] = Field(None, env="VERTEXAI_PROJECT")
    vertexai_location: Optional[str] = Field(None, env="VERTEXAI_LOCATION")
    vertexai_credentials: Optional[str] = Field(None, env="VERTEXAI_CREDENTIALS")

    keycloak_url: str = Field(..., env="KEYCLOAK_URL")
    keycloak_realm: str = Field(..., env="KEYCLOAK_REALM")
    keycloak_client_id: str = Field(..., env="KEYCLOAK_CLIENT_ID")
    keycloak_client_secret: str = Field(..., env="KEYCLOAK_CLIENT_SECRET")
    keycloak_audience: str = Field(..., env="KEYCLOAK_AUDIENCE")

    cors_allowed_origins: str = Field(
        "http://localhost:3000,http://localhost:8080", env="CORS_ALLOWED_ORIGINS"
    )

    log_level: str = Field("INFO", env="LOG_LEVEL")
    log_format: str = Field("json", env="LOG_FORMAT")

    langsmith_tracing: Optional[str] = Field(None, env="LANGSMITH_TRACING")
    langsmith_endpoint: Optional[str] = Field(None, env="LANGSMITH_ENDPOINT")
    langsmith_api_key: Optional[str] = Field(None, env="LANGSMITH_API_KEY")
    langsmith_project: Optional[str] = Field(None, env="LANGSMITH_PROJECT")

    serper_api_key: Optional[str] = Field(None, env="SERPER_API_KEY")

    @field_validator("environment")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        allowed = ["development", "staging", "production", "test"]
        if v not in allowed:
            raise ValueError(f"Environment must be one of {allowed}")
        return v

    @field_validator("cors_allowed_origins")
    @classmethod
    def validate_cors_origins(cls, v: str) -> str:
        origins = [origin.strip() for origin in v.split(",") if origin.strip()]
        if not origins:
            raise ValueError("At least one CORS origin must be specified")
        return v

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    try:
        logger.info("🔧 Carregando configurações da aplicação...")
        settings = Settings()
        logger.info("✅ Configurações carregadas com sucesso")
        logger.debug(f"🔍 Ambiente: {settings.environment}")
        logger.debug(f"🔍 Debug: {settings.debug}")
        logger.debug(f"🔍 Host: {settings.host}:{settings.port}")
        return settings
    except Exception as e:
        logger.error(f"❌ Falha ao carregar configurações: {e}")
        raise


settings = get_settings()
