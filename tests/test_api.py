"""
Testes para os endpoints da API.
"""
import pytest
from fastapi.testclient import TestClient


def test_read_root(client: TestClient):
    """Testa o endpoint raiz da API."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert data["message"] == "API online e funcionando!"


def test_health_check(client: TestClient):
    """Testa o endpoint de health check."""
    response = client.get("/health/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert data["message"] == "API saudável"
    assert "data" in data
    assert data["data"]["status"] == "ok"


def test_health_ready(client: TestClient):
    """Testa o endpoint de readiness check."""
    response = client.get("/health/ready")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert data["message"] == "API pronta"


def test_health_live(client: TestClient):
    """Testa o endpoint de liveness check."""
    response = client.get("/health/live")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert data["message"] == "API viva"


def test_docs_endpoint(client: TestClient):
    """Testa se a documentação da API está disponível."""
    response = client.get("/docs")
    assert response.status_code == 200


def test_openapi_schema(client: TestClient):
    """Testa se o schema OpenAPI está disponível."""
    response = client.get("/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert "openapi" in data
    assert "info" in data
    assert data["info"]["title"] == "IA-MARKDOWN API"


@pytest.mark.integration
def test_chat_endpoint_requires_auth(client: TestClient):
    """Testa que o endpoint de chat requer autenticação."""
    response = client.post("/chat/multi", json={
        "pergunta": "teste",
        "session_id": "test-session"
    })
    assert response.status_code == 401


@pytest.mark.integration
def test_documents_endpoint_requires_auth(client: TestClient):
    """Testa que o endpoint de documentos requer autenticação."""
    response = client.get("/documents/")
    assert response.status_code == 401


@pytest.mark.integration
def test_users_endpoint_requires_auth(client: TestClient):
    """Testa que o endpoint de usuários requer autenticação."""
    response = client.get("/users/profile")
    assert response.status_code == 401 