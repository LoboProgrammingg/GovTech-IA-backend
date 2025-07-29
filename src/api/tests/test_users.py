import asyncio

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.database import SessionLocal
from src.api.dependencies import get_db
from src.api.main import app
from src.api.schemas.user import UserCreate, UserUpdate


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def event_loop():
    loop = asyncio.get_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def override_get_db():
    async def _override():
        async with SessionLocal() as session:
            yield session

    app.dependency_overrides[get_db] = _override
    yield
    app.dependency_overrides[get_db] = get_db


@pytest.mark.anyio
async def test_create_list_update_delete_user(override_get_db):
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # Criar usuário
        user_data = {
            "email": "testuser@example.com",
            "full_name": "Test User",
            "password": "testpassword123",
            "role": "user",
        }
        response = await ac.post(
            "/users/", json=user_data, headers={"Authorization": "Bearer admin-token"}
        )
        assert response.status_code == 201
        user = response.json()
        user_id = user["id"]
        assert user["email"] == user_data["email"]

        # Listar usuários
        response = await ac.get(
            "/users/", headers={"Authorization": "Bearer admin-token"}
        )
        assert response.status_code == 200
        users = response.json()
        assert any(u["email"] == user_data["email"] for u in users)

        # Buscar usuário por ID
        response = await ac.get(
            f"/users/{user_id}", headers={"Authorization": "Bearer admin-token"}
        )
        assert response.status_code == 200
        user_by_id = response.json()
        assert user_by_id["email"] == user_data["email"]

        # Atualizar usuário
        update_data = {"full_name": "Updated User"}
        response = await ac.put(
            f"/users/{user_id}",
            json=update_data,
            headers={"Authorization": "Bearer admin-token"},
        )
        assert response.status_code == 200
        updated_user = response.json()
        assert updated_user["full_name"] == "Updated User"

        # Deletar usuário
        response = await ac.delete(
            f"/users/{user_id}", headers={"Authorization": "Bearer admin-token"}
        )
        assert response.status_code == 200
        deleted_user = response.json()
        assert deleted_user["id"] == user_id

        # Buscar usuário deletado
        response = await ac.get(
            f"/users/{user_id}", headers={"Authorization": "Bearer admin-token"}
        )
        assert response.status_code == 404
