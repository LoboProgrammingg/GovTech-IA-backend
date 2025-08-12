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

    keycloak_verify_ssl: bool = Field(True, env="VERIFY_SSL")
    keycloak_ssl_required: str = Field("external", env="SSL_REQUIRED")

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

    vite_keycloak_url: Optional[str] = Field(None, env="VITE_KEYCLOAK_URL")
    vite_keycloak_realm: Optional[str] = Field(None, env="VITE_KEYCLOAK_REALM")
    vite_keycloak_client_id: Optional[str] = Field(None, env="VITE_KEYCLOAK_CLIENT_ID")
    vite_api_url: Optional[str] = Field(None, env="VITE_API_URL")

    reflection_enabled: Optional[str] = Field(None, env="REFLECTION_ENABLED")
    reflection_thinking_steps: Optional[str] = Field(
        None, env="REFLECTION_THINKING_STEPS"
    )
    web_search_enabled: Optional[str] = Field(None, env="WEB_SEARCH_ENABLED")
    web_search_num_results: Optional[str] = Field(None, env="WEB_SEARCH_NUM_RESULTS")
    web_search_provider: Optional[str] = Field(None, env="WEB_SEARCH_PROVIDER")
    web_search_timeout: Optional[str] = Field(None, env="WEB_SEARCH_TIMEOUT")

    metrics_enabled: Optional[str] = Field(None, env="METRICS_ENABLED")
    health_check_enabled: Optional[str] = Field(None, env="HEALTH_CHECK_ENABLED")
    logging_level: Optional[str] = Field(None, env="LOGGING_LEVEL")

    cache_enabled: Optional[str] = Field(None, env="CACHE_ENABLED")
    cache_ttl: Optional[str] = Field(None, env="CACHE_TTL")
    cache_max_size: Optional[str] = Field(None, env="CACHE_MAX_SIZE")

    @field_validator("environment")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        allowed = ["development", "homologation", "staging", "production", "test"]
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

    @field_validator("keycloak_url")
    @classmethod
    def validate_keycloak_url(cls, v: str) -> str:
        if not v.startswith(
            (
                "https://dev.login.mt.gov.br",
                "https://hml.login.mt.gov.br",
                "https://login.mt.gov.br",
            )
        ):
            logger.warning(
                f"⚠️ URL do Keycloak pode não estar correta para MT Login: {v}"
            )
        return v

    @field_validator("keycloak_realm")
    @classmethod
    def validate_keycloak_realm(cls, v: str) -> str:
        if v != "mt-realm":
            logger.warning(
                f"⚠️ Realm do Keycloak pode não estar correto para MT Login: {v}"
            )
        return v

    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    try:
        settings = Settings()
        return settings
    except Exception as e:
        logger.error(f"❌ Falha ao carregar configurações: {e}")
        raise


settings = get_settings()
