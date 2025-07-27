from fastapi import APIRouter, Body, Depends, HTTPException, status
from prompt.prompt_template import PROMPT_SISTEMA_MTI_FINAL

from api.crud import prompt_crud
from api.keycloak import require_roles
from api.schemas.prompt import Prompt

router = APIRouter(
    prefix="/prompts",
    tags=["Prompt Management"],
    dependencies=[Depends(require_roles("admin"))],
)


@router.post(
    "/",
    response_model=Prompt,
    status_code=status.HTTP_201_CREATED,
    summary="Criar um novo prompt",
    description="Cria um novo prompt para a IA. Protegido por JWT e role admin.",
)
def create_new_prompt(prompt_in: Prompt):
    if prompt_crud.get_prompt_by_name(prompt_in.name):
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"O prompt com o nome '{prompt_in.name}' já existe.",
        )
    return prompt_crud.create_prompt(prompt_in)


@router.get(
    "/",
    response_model=list[Prompt],
    summary="Listar todos os prompts",
    description="Retorna todos os prompts disponíveis. Protegido por JWT e role admin.",
)
def list_prompts():
    return prompt_crud.get_prompts()


@router.get(
    "/{name}",
    response_model=Prompt,
    summary="Obter um prompt específico",
    description="Retorna um prompt específico pelo nome. Protegido por JWT e role admin.",
)
def get_prompt(name: str):
    prompt = prompt_crud.get_prompt_by_name(name)
    if not prompt:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            f"Prompt com nome '{name}' não encontrado.",
        )
    return prompt


@router.put(
    "/{name}",
    response_model=Prompt,
    summary="Atualizar um prompt",
    description="Atualiza um prompt existente. Protegido por JWT e role admin.",
)
def update_prompt(name: str, prompt_update: Prompt):
    updated_prompt = prompt_crud.update_prompt(name, prompt_update)
    if not updated_prompt:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            f"Prompt com nome '{name}' não encontrado.",
        )
    return updated_prompt


@router.delete(
    "/{name}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Deletar um prompt",
    description="Remove um prompt. Protegido por JWT e role admin.",
)
def delete_prompt(name: str):
    if not prompt_crud.delete_prompt(name):
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            f"Prompt com nome '{name}' não encontrado.",
        )


@router.get(
    "/system/default",
    summary="Obter o prompt do sistema padrão",
    description="Retorna o prompt do sistema padrão da IA.",
)
def get_system_prompt():
    return {"content": PROMPT_SISTEMA_MTI_FINAL}
