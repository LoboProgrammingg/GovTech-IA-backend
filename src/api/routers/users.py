from typing import List

from fastapi import APIRouter, Body, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.keycloak import get_current_user, require_roles
from ..crud import user_crud
from ..dependencies import get_db
from ..schemas.user import PasswordUpdate, ProfileUpdate, User, UserCreate, UserUpdate

router = APIRouter(
    prefix="/users",
    tags=["Users"],
    responses={404: {"description": "Not found"}},
)


@router.get(
    "/profile",
    summary="Obter perfil do usuário autenticado",
    description="Retorna os claims do usuário autenticado via JWT do Keycloak. Protegido por JWT.",
)
def read_current_user_profile(user=Depends(get_current_user)):
    return {"user": user}


@router.put(
    "/profile",
    response_model=User,
    summary="Atualizar perfil do usuário autenticado",
    description="Atualiza os dados do perfil do usuário autenticado. Protegido por JWT.",
)
async def update_current_user_profile(
    profile_in: ProfileUpdate,
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user_update_data = UserUpdate(**profile_in.model_dump())
    updated_user = await user_crud.update_user(db, user["sub"], user_update_data)
    if not updated_user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    return updated_user


@router.put(
    "/password",
    summary="Alterar a senha do usuário autenticado",
    description="Altera a senha do usuário autenticado. Protegido por JWT.",
)
async def update_current_user_password(
    password_in: PasswordUpdate,
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user_update_data = UserUpdate(password=password_in.new_password)
    updated_user = await user_crud.update_user(db, user["sub"], user_update_data)
    if not updated_user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    return {"message": "Senha alterada com sucesso."}


@router.get(
    "/",
    response_model=List[User],
    summary="Listar todos os usuários",
    description="Lista todos os usuários do sistema. Protegido por JWT e requer role 'admin'.",
)
async def read_all_users(
    skip: int = 0,
    limit: int = 100,
    admin=Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    users = await user_crud.get_users(db, skip=skip, limit=limit)
    return users


@router.post(
    "/",
    response_model=User,
    status_code=status.HTTP_201_CREATED,
    summary="Criar um novo usuário",
    description="Cria um novo usuário no sistema. Protegido por JWT e requer role 'admin'. O email deve ser único.",
)
async def create_new_user(
    user_in: UserCreate = Body(
        ...,
        example={
            "email": "novo@exemplo.com",
            "full_name": "Novo Usuário",
            "password": "senhaForte123",
            "role": "user",
        },
        description="Dados do novo usuário a ser criado.",
    ),
    admin=Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    existing = await user_crud.get_user_by_email(db, user_in.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email já cadastrado.")
    new_user = await user_crud.create_user(db, user_in)
    return new_user


@router.get(
    "/{user_id}",
    response_model=User,
    summary="Obter usuário por ID",
    description="Obtém um usuário pelo ID. Protegido por JWT e requer role 'admin'.",
)
async def read_user_by_id(
    user_id: int,
    admin=Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    db_user = await user_crud.get_user(db, user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    return db_user


@router.put(
    "/{user_id}",
    response_model=User,
    summary="Atualizar um usuário",
    description="Atualiza os dados de um usuário pelo ID. Protegido por JWT e requer role 'admin'.",
)
async def update_existing_user(
    user_id: int,
    user_in: UserUpdate,
    admin=Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    db_user = await user_crud.get_user(db, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    updated_user = await user_crud.update_user(db, user_id, user_in)
    return updated_user


@router.delete(
    "/{user_id}",
    response_model=User,
    summary="Deletar um usuário",
    description="Remove um usuário do sistema pelo ID. Protegido por JWT e requer role 'admin'.",
)
async def delete_existing_user(
    user_id: int,
    admin=Depends(require_roles("admin")),
    db: AsyncSession = Depends(get_db),
):
    if user_id == admin["sub"]:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Administradores não podem deletar a si mesmos.",
        )
    deleted_user = await user_crud.delete_user(db, user_id)
    if not deleted_user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    return deleted_user
