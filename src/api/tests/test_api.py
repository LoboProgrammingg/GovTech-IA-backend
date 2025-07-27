"""
Testes para a API FastAPI
"""
import pytest
from fastapi.testclient import TestClient


def test_read_root(client: TestClient):
    """Testa o endpoint raiz da API"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    assert data["message"] == "API online e funcionando!"


def test_chat_multi_endpoint_exists(client: TestClient):
    """Testa se o endpoint de chat multi existe"""
    response = client.post("/chat/multi")
    assert response.status_code == 401


def test_chat_multi_with_valid_data(client: TestClient, sample_question, sample_session_id):
    """Testa o endpoint de chat multi com dados válidos"""
    data = {
        "pergunta": sample_question,
        "session_id": sample_session_id
    }
    response = client.post("/chat/multi", data=data)
    
    assert response.status_code == 401


def test_api_documentation_available(client: TestClient):
    """Testa se a documentação da API está disponível"""
    response = client.get("/docs")
    assert response.status_code == 200


def test_openapi_schema_available(client: TestClient):
    """Testa se o schema OpenAPI está disponível"""
    response = client.get("/openapi.json")
    assert response.status_code == 200
    assert "openapi" in response.json()