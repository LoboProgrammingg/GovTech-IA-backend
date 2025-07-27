"""
Configuração e fixtures para testes.
"""
import pytest
from fastapi.testclient import TestClient

from src.api.main import app


@pytest.fixture
def client():
    """Fixture para criar um cliente de teste da API."""
    return TestClient(app)


@pytest.fixture
def mock_settings(monkeypatch):
    """Fixture para mock das configurações de teste."""
    test_settings = {
        "access_token_secret_key": "test_secret_key",
        "refresh_token_secret_key": "test_refresh_key",
        "access_token_expire_minutes": 30,
        "refresh_token_expire_minutes": 10080,
        "secret_key": "test_secret",
        "database_url": "sqlite:///./test.db",
        "keycloak_url": "http://localhost:8080",
        "keycloak_realm": "test-realm",
        "keycloak_client_id": "test-client",
        "keycloak_client_secret": "test-secret",
        "keycloak_audience": "test-audience",
        "redis_url": "redis://localhost:6379/0",
        "cors_allowed_origins": "http://localhost:3000,http://localhost:8080",
        "environment": "test",
    }
    
    for key, value in test_settings.items():
        monkeypatch.setenv(key.upper(), str(value))
    
    return test_settings 