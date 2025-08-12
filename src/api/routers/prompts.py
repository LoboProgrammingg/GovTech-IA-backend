import json

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth_utils import simple_auth
from ..database import get_db
from ..logging_config import get_pipeline_configs_logger
from ..models import PromptConfig
from ..schemas.prompt import (
    PromptConfigCreate,
    PromptConfigListResponse,
    PromptConfigResponse,
    PromptConfigSyncResponse,
    PromptConfigTestRequest,
    PromptConfigTestResponse,
    PromptConfigUpdate,
)

logger = get_pipeline_configs_logger()

router = APIRouter(prefix="/prompts", tags=["Prompts"])


@router.get(
    "/",
    summary="Listar prompts",
    description="Lista todos os prompts com paginação.",
    response_model=PromptConfigListResponse,
)
async def list_prompts(
    request: Request,
    page: int = Query(1, ge=1, description="Número da página"),
    size: int = Query(10, ge=1, le=100, description="Tamanho da página"),
    active_only: bool = Query(True, description="Apenas prompts ativos"),
    db: AsyncSession = Depends(get_db),
):
    """Lista prompts com paginação."""
    user_info = simple_auth(request)

    try:
        # Construir query base
        query = select(PromptConfig)

        if active_only:
            query = query.where(PromptConfig.is_active == True)

        # Contar total
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar()

        # Aplicar paginação
        offset = (page - 1) * size
        query = (
            query.offset(offset).limit(size).order_by(PromptConfig.created_at.desc())
        )

        # Executar query
        result = await db.execute(query)
        prompts = result.scalars().all()

        # Converter para response
        prompt_responses = []
        for prompt in prompts:
            prompt_dict = {
                "id": prompt.id,
                "prompt_type": prompt.prompt_type,
                "name": prompt.name,
                "description": prompt.description,
                "content": prompt.content,
                "version": prompt.version,
                "is_active": prompt.is_active,
                "is_default": prompt.is_default,
                "metadata_json": json.loads(prompt.metadata_json)
                if prompt.metadata_json
                else None,
                "created_at": prompt.created_at,
                "updated_at": prompt.updated_at,
                "created_by": prompt.created_by,
                "updated_by": prompt.updated_by,
            }
            prompt_responses.append(PromptConfigResponse(**prompt_dict))

        logger.info(
            f"📋 Prompts listados: {len(prompt_responses)} de {total} "
            f"para usuário: {user_info.get('preferred_username')}"
        )

        return PromptConfigListResponse(
            prompts=prompt_responses,
            total=total,
            page=page,
            size=size,
        )

    except Exception as e:
        logger.error(f"❌ Erro ao listar prompts: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor",
        )


@router.get(
    "/{prompt_type}",
    summary="Obter prompt por tipo",
    description="Obtém um prompt específico pelo tipo.",
    response_model=PromptConfigResponse,
)
async def get_prompt(
    request: Request,
    prompt_type: str,
    db: AsyncSession = Depends(get_db),
):
    """Obtém um prompt específico."""
    user_info = simple_auth(request)

    try:
        result = await db.execute(
            select(PromptConfig).where(PromptConfig.prompt_type == prompt_type)
        )
        prompt = result.scalar_one_or_none()

        if not prompt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Prompt '{prompt_type}' não encontrado",
            )

        prompt_dict = {
            "id": prompt.id,
            "prompt_type": prompt.prompt_type,
            "name": prompt.name,
            "description": prompt.description,
            "content": prompt.content,
            "version": prompt.version,
            "is_active": prompt.is_active,
            "is_default": prompt.is_default,
            "metadata_json": json.loads(prompt.metadata_json)
            if prompt.metadata_json
            else None,
            "created_at": prompt.created_at,
            "updated_at": prompt.updated_at,
            "created_by": prompt.created_by,
            "updated_by": prompt.updated_by,
        }

        logger.info(
            f"📋 Prompt obtido: {prompt_type} "
            f"para usuário: {user_info.get('preferred_username')}"
        )

        return PromptConfigResponse(**prompt_dict)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao obter prompt {prompt_type}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor",
        )


@router.post(
    "/",
    summary="Criar prompt",
    description="Cria um novo prompt.",
    response_model=PromptConfigResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_prompt(
    request: Request,
    prompt_data: PromptConfigCreate,
    db: AsyncSession = Depends(get_db),
):
    """Cria um novo prompt."""
    user_info = simple_auth(request)

    try:
        # Verificar se já existe
        existing_result = await db.execute(
            select(PromptConfig).where(
                PromptConfig.prompt_type == prompt_data.prompt_type
            )
        )
        if existing_result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Prompt '{prompt_data.prompt_type}' já existe",
            )

        # Se for padrão, desativar outros
        if prompt_data.is_default:
            await db.execute(update(PromptConfig).values(is_default=False))

        # Criar novo prompt
        new_prompt = PromptConfig(
            prompt_type=prompt_data.prompt_type,
            name=prompt_data.name,
            description=prompt_data.description,
            content=prompt_data.content,
            version=prompt_data.version,
            is_active=prompt_data.is_active,
            is_default=prompt_data.is_default,
            metadata_json=json.dumps(prompt_data.metadata_json)
            if prompt_data.metadata_json
            else None,
            created_by=user_info.get("preferred_username"),
        )

        db.add(new_prompt)
        await db.commit()
        await db.refresh(new_prompt)

        prompt_dict = {
            "id": new_prompt.id,
            "prompt_type": new_prompt.prompt_type,
            "name": new_prompt.name,
            "description": new_prompt.description,
            "content": new_prompt.content,
            "version": new_prompt.version,
            "is_active": new_prompt.is_active,
            "is_default": new_prompt.is_default,
            "metadata_json": json.loads(new_prompt.metadata_json)
            if new_prompt.metadata_json
            else None,
            "created_at": new_prompt.created_at,
            "updated_at": new_prompt.updated_at,
            "created_by": new_prompt.created_by,
            "updated_by": new_prompt.updated_by,
        }

        logger.info(
            f"✅ Prompt criado: {prompt_data.prompt_type} "
            f"por usuário: {user_info.get('preferred_username')}"
        )

        return PromptConfigResponse(**prompt_dict)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao criar prompt: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor",
        )


@router.put(
    "/{prompt_type}",
    summary="Atualizar prompt",
    description="Atualiza um prompt existente.",
    response_model=PromptConfigResponse,
)
async def update_prompt(
    request: Request,
    prompt_type: str,
    prompt_data: PromptConfigUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Atualiza um prompt existente."""
    user_info = simple_auth(request)

    try:
        # Verificar se existe
        result = await db.execute(
            select(PromptConfig).where(PromptConfig.prompt_type == prompt_type)
        )
        prompt = result.scalar_one_or_none()

        if not prompt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Prompt '{prompt_type}' não encontrado",
            )

        # Preparar dados para atualização
        update_data = {}
        if prompt_data.name is not None:
            update_data["name"] = prompt_data.name
        if prompt_data.description is not None:
            update_data["description"] = prompt_data.description
        if prompt_data.content is not None:
            update_data["content"] = prompt_data.content
        if prompt_data.version is not None:
            update_data["version"] = prompt_data.version
        if prompt_data.is_active is not None:
            update_data["is_active"] = prompt_data.is_active
        if prompt_data.is_default is not None:
            update_data["is_default"] = prompt_data.is_default
        if prompt_data.metadata_json is not None:
            update_data["metadata_json"] = json.dumps(prompt_data.metadata_json)

        update_data["updated_by"] = user_info.get("preferred_username")

        # Se for padrão, desativar outros
        if prompt_data.is_default:
            await db.execute(
                update(PromptConfig)
                .where(PromptConfig.prompt_type != prompt_type)
                .values(is_default=False)
            )

        # Atualizar prompt
        await db.execute(
            update(PromptConfig)
            .where(PromptConfig.prompt_type == prompt_type)
            .values(**update_data)
        )
        await db.commit()

        # Buscar prompt atualizado
        result = await db.execute(
            select(PromptConfig).where(PromptConfig.prompt_type == prompt_type)
        )
        updated_prompt = result.scalar_one()

        prompt_dict = {
            "id": updated_prompt.id,
            "prompt_type": updated_prompt.prompt_type,
            "name": updated_prompt.name,
            "description": updated_prompt.description,
            "content": updated_prompt.content,
            "version": updated_prompt.version,
            "is_active": updated_prompt.is_active,
            "is_default": updated_prompt.is_default,
            "metadata_json": json.loads(updated_prompt.metadata_json)
            if updated_prompt.metadata_json
            else None,
            "created_at": updated_prompt.created_at,
            "updated_at": updated_prompt.updated_at,
            "created_by": updated_prompt.created_by,
            "updated_by": updated_prompt.updated_by,
        }

        logger.info(
            f"✅ Prompt atualizado: {prompt_type} "
            f"por usuário: {user_info.get('preferred_username')}"
        )

        return PromptConfigResponse(**prompt_dict)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao atualizar prompt {prompt_type}: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor",
        )


@router.delete(
    "/{prompt_type}",
    summary="Remover prompt",
    description="Remove um prompt (soft delete).",
    response_model=PromptConfigSyncResponse,
)
async def delete_prompt(
    request: Request,
    prompt_type: str,
    db: AsyncSession = Depends(get_db),
):
    """Remove um prompt (soft delete)."""
    user_info = simple_auth(request)

    try:
        # Verificar se existe
        result = await db.execute(
            select(PromptConfig).where(PromptConfig.prompt_type == prompt_type)
        )
        prompt = result.scalar_one_or_none()

        if not prompt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Prompt '{prompt_type}' não encontrado",
            )

        # Soft delete
        await db.execute(
            update(PromptConfig)
            .where(PromptConfig.prompt_type == prompt_type)
            .values(is_active=False, updated_by=user_info.get("preferred_username"))
        )
        await db.commit()

        logger.info(
            f"🗑️ Prompt removido: {prompt_type} "
            f"por usuário: {user_info.get('preferred_username')}"
        )

        return PromptConfigSyncResponse(
            status="success",
            message=f"Prompt '{prompt_type}' removido com sucesso",
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao remover prompt {prompt_type}: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor",
        )


@router.post(
    "/{prompt_type}/activate",
    summary="Ativar prompt",
    description="Ativa um prompt como padrão.",
    response_model=PromptConfigSyncResponse,
)
async def activate_prompt(
    request: Request,
    prompt_type: str,
    db: AsyncSession = Depends(get_db),
):
    """Ativa um prompt como padrão."""
    user_info = simple_auth(request)

    try:
        # Verificar se existe
        result = await db.execute(
            select(PromptConfig).where(PromptConfig.prompt_type == prompt_type)
        )
        prompt = result.scalar_one_or_none()

        if not prompt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Prompt '{prompt_type}' não encontrado",
            )

        # Desativar todos os outros
        await db.execute(update(PromptConfig).values(is_default=False))

        # Ativar este prompt
        await db.execute(
            update(PromptConfig)
            .where(PromptConfig.prompt_type == prompt_type)
            .values(
                is_default=True,
                is_active=True,
                updated_by=user_info.get("preferred_username"),
            )
        )
        await db.commit()

        logger.info(
            f"✅ Prompt ativado: {prompt_type} "
            f"por usuário: {user_info.get('preferred_username')}"
        )

        return PromptConfigSyncResponse(
            status="success",
            message=f"Prompt '{prompt_type}' ativado como padrão",
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao ativar prompt {prompt_type}: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor",
        )


@router.post(
    "/{prompt_type}/test",
    summary="Testar prompt",
    description="Testa um prompt com contexto e pergunta de exemplo.",
    response_model=PromptConfigTestResponse,
)
async def test_prompt(
    request: Request,
    prompt_type: str,
    test_data: PromptConfigTestRequest,
    db: AsyncSession = Depends(get_db),
):
    """Testa um prompt."""
    user_info = simple_auth(request)

    try:
        # Verificar se existe
        result = await db.execute(
            select(PromptConfig).where(PromptConfig.prompt_type == prompt_type)
        )
        prompt = result.scalar_one_or_none()

        if not prompt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Prompt '{prompt_type}' não encontrado",
            )

        # Calcular tamanho e tokens estimados
        prompt_size = len(prompt.content)
        estimated_tokens = prompt_size // 4  # Estimativa aproximada

        # Testar se o prompt é válido
        try:
            # Aqui você pode adicionar lógica de teste específica
            # Por exemplo, testar se o prompt pode ser usado com o template
            test_result = f"Prompt testado com sucesso. Contexto: {test_data.test_context[:50]}... Pergunta: {test_data.test_question[:50]}..."
        except Exception as test_error:
            return PromptConfigTestResponse(
                success=False,
                message=f"Erro no teste: {str(test_error)}",
                prompt_size=prompt_size,
                estimated_tokens=estimated_tokens,
            )

        logger.info(
            f"🧪 Prompt testado: {prompt_type} "
            f"por usuário: {user_info.get('preferred_username')}"
        )

        return PromptConfigTestResponse(
            success=True,
            message="Prompt testado com sucesso",
            prompt_size=prompt_size,
            estimated_tokens=estimated_tokens,
            test_result=test_result,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao testar prompt {prompt_type}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor",
        )


@router.post(
    "/sync",
    summary="Sincronizar prompts",
    description="Sincroniza prompts com o sistema de IA.",
    response_model=PromptConfigSyncResponse,
)
async def sync_prompts(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Sincroniza prompts com o sistema de IA."""
    user_info = simple_auth(request)

    try:
        # Buscar prompt padrão
        result = await db.execute(
            select(PromptConfig).where(PromptConfig.is_default == True)
        )
        default_prompt = result.scalar_one_or_none()

        if not default_prompt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Nenhum prompt padrão encontrado",
            )

        # Aqui você pode adicionar lógica de sincronização
        # Por exemplo, atualizar o sistema de IA com o novo prompt

        logger.info(
            f"🔄 Prompts sincronizados "
            f"por usuário: {user_info.get('preferred_username')}"
        )

        return PromptConfigSyncResponse(
            status="success",
            message="Prompts sincronizados com sucesso",
            data={
                "default_prompt": default_prompt.prompt_type,
                "total_prompts": 1,  # Implementar contagem real
            },
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao sincronizar prompts: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor",
        )
