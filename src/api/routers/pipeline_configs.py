from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from ...ai.pipeline.config_manager import (
    get_configurations,
    reset_to_defaults,
    update_configuration,
)
from ..auth_utils import simple_auth
from ..database import get_db
from ..logging_config import get_pipeline_configs_logger
from ..models import PipelineConfig
from ..schemas.pipeline import (
    PipelineConfigCreate,
    PipelineConfigListResponse,
    PipelineConfigSingleResponse,
    PipelineConfigSyncResponse,
    PipelineConfigUpdate,
    PipelineConfigUpdateResponse,
)

logger = get_pipeline_configs_logger()

router = APIRouter(
    prefix="/pipeline-configs",
    tags=["Pipeline Configurations"],
)


@router.get(
    "/",
    summary="Listar configurações do pipeline",
    description="Retorna todas as configurações do pipeline armazenadas no banco de dados.",
    response_model=PipelineConfigListResponse,
)
async def list_pipeline_configs(request: Request, db: AsyncSession = Depends(get_db)):
    """Lista todas as configurações do pipeline."""
    user_info = simple_auth(request)

    try:
        logger.info(
            f"📋 Listando configurações do pipeline para usuário: "
            f"{user_info.get('preferred_username')}"
        )

        result = await db.execute(
            select(PipelineConfig).where(PipelineConfig.is_active == True)
        )
        configs = result.scalars().all()

        logger.info(f"✅ Configurações listadas: {len(configs)} encontradas")

        return {
            "status": "success",
            "message": f"Configurações de {len(configs)} pipelines encontradas",
            "data": configs,
        }

    except Exception as e:
        logger.error(f"❌ Erro ao listar configurações: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno ao listar configurações: {str(e)}",
        )


@router.get(
    "/{pipeline_type}",
    summary="Obter configuração específica do pipeline",
    description="Retorna a configuração de um pipeline específico por tipo.",
    response_model=PipelineConfigSingleResponse,
)
async def get_pipeline_config(
    pipeline_type: str, request: Request, db: AsyncSession = Depends(get_db)
):
    """Obtém uma configuração específica do pipeline."""
    user_info = simple_auth(request)

    try:
        logger.info(
            f"🔍 Buscando configuração do pipeline: {pipeline_type} "
            f"para usuário: {user_info.get('preferred_username')}"
        )

        result = await db.execute(
            select(PipelineConfig).where(
                PipelineConfig.pipeline_type == pipeline_type,
                PipelineConfig.is_active == True,
            )
        )
        config = result.scalar_one_or_none()

        if not config:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Configuração para pipeline '{pipeline_type}' não encontrada",
            )

        logger.info(f"✅ Configuração encontrada: {pipeline_type}")

        return {
            "status": "success",
            "message": f"Configuração do pipeline '{pipeline_type}' encontrada",
            "data": config,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao buscar configuração: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno ao buscar configuração: {str(e)}",
        )


@router.post(
    "/",
    summary="Criar nova configuração do pipeline",
    description="Cria uma nova configuração do pipeline.",
    response_model=PipelineConfigSingleResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_pipeline_config(
    config_data: PipelineConfigCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Cria uma nova configuração do pipeline."""
    user_info = simple_auth(request)
    username = user_info.get("preferred_username", "unknown")

    try:
        logger.info(
            f"➕ Criando configuração do pipeline: {config_data.pipeline_type} "
            f"para usuário: {username}"
        )

        existing_result = await db.execute(
            select(PipelineConfig).where(
                PipelineConfig.pipeline_type == config_data.pipeline_type
            )
        )
        existing_config = existing_result.scalar_one_or_none()

        if existing_config:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Configuração para pipeline '{config_data.pipeline_type}' já existe",
            )

        new_config = PipelineConfig(
            pipeline_type=config_data.pipeline_type,
            model=config_data.model,
            temperature=int(config_data.temperature * 100),
            max_output_tokens=config_data.max_output_tokens,
            thinking_budget=config_data.thinking_budget,
            created_by=username,
        )

        db.add(new_config)
        await db.commit()
        await db.refresh(new_config)

        update_configuration(
            config_data.pipeline_type,
            {
                "model": config_data.model,
                "temperature": config_data.temperature,
                "max_output_tokens": config_data.max_output_tokens,
                "thinking_budget": config_data.thinking_budget,
            },
        )

        logger.info(f"✅ Configuração criada: {config_data.pipeline_type}")

        return {
            "status": "success",
            "message": f"Configuração do pipeline '{config_data.pipeline_type}' criada com sucesso",
            "data": new_config,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao criar configuração: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno ao criar configuração: {str(e)}",
        )


@router.put(
    "/{pipeline_type}",
    summary="Atualizar configuração do pipeline",
    description="Atualiza a configuração de um pipeline específico.",
    response_model=PipelineConfigUpdateResponse,
)
async def update_pipeline_config(
    pipeline_type: str,
    config_update: PipelineConfigUpdate,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Atualiza uma configuração do pipeline."""
    user_info = simple_auth(request)
    username = user_info.get("preferred_username", "unknown")

    try:
        logger.info(
            f"🔄 Atualizando configuração do pipeline: {pipeline_type} "
            f"para usuário: {username}"
        )

        result = await db.execute(
            select(PipelineConfig).where(
                PipelineConfig.pipeline_type == pipeline_type,
                PipelineConfig.is_active == True,
            )
        )
        config = result.scalar_one_or_none()

        if not config:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Configuração para pipeline '{pipeline_type}' não encontrada",
            )

        update_data = {}
        updated_fields = []

        if config_update.model is not None:
            update_data["model"] = config_update.model
            updated_fields.append("model")

        if config_update.temperature is not None:
            update_data["temperature"] = int(config_update.temperature * 100)
            updated_fields.append("temperature")

        if config_update.max_output_tokens is not None:
            update_data["max_output_tokens"] = config_update.max_output_tokens
            updated_fields.append("max_output_tokens")

        if config_update.thinking_budget is not None:
            update_data["thinking_budget"] = config_update.thinking_budget
            updated_fields.append("thinking_budget")

        if config_update.is_active is not None:
            update_data["is_active"] = config_update.is_active
            updated_fields.append("is_active")

        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Nenhum campo foi fornecido para atualização",
            )

        update_data["updated_by"] = username

        await db.execute(
            update(PipelineConfig)
            .where(PipelineConfig.id == config.id)
            .values(**update_data)
        )
        await db.commit()

        result = await db.execute(
            select(PipelineConfig).where(PipelineConfig.id == config.id)
        )
        updated_config = result.scalar_one()

        sync_data = {}
        if "model" in update_data:
            sync_data["model"] = update_data["model"]
        if "temperature" in update_data:
            sync_data["temperature"] = update_data["temperature"] / 100.0
        if "max_output_tokens" in update_data:
            sync_data["max_output_tokens"] = update_data["max_output_tokens"]
        if "thinking_budget" in update_data:
            sync_data["thinking_budget"] = update_data["thinking_budget"]

        if sync_data:
            update_configuration(pipeline_type, sync_data)

        logger.info(f"✅ Configuração atualizada: {pipeline_type}")

        return {
            "status": "success",
            "message": f"Configuração do pipeline '{pipeline_type}' atualizada com sucesso",
            "data": updated_config,
            "updated_fields": updated_fields,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao atualizar configuração: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno ao atualizar configuração: {str(e)}",
        )


@router.delete(
    "/{pipeline_type}",
    summary="Desativar configuração do pipeline",
    description="Desativa uma configuração do pipeline (soft delete).",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def deactivate_pipeline_config(
    pipeline_type: str, request: Request, db: AsyncSession = Depends(get_db)
):
    """Desativa uma configuração do pipeline."""
    user_info = simple_auth(request)
    username = user_info.get("preferred_username", "unknown")

    try:
        logger.info(
            f"🗑️ Desativando configuração do pipeline: {pipeline_type} "
            f"para usuário: {username}"
        )

        result = await db.execute(
            select(PipelineConfig).where(
                PipelineConfig.pipeline_type == pipeline_type,
                PipelineConfig.is_active == True,
            )
        )
        config = result.scalar_one_or_none()

        if not config:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Configuração para pipeline '{pipeline_type}' não encontrada",
            )

        await db.execute(
            update(PipelineConfig)
            .where(PipelineConfig.id == config.id)
            .values(is_active=False, updated_by=username)
        )
        await db.commit()

        logger.info(f"✅ Configuração desativada: {pipeline_type}")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao desativar configuração: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno ao desativar configuração: {str(e)}",
        )


@router.post(
    "/sync",
    summary="Sincronizar configurações",
    description="Sincroniza as configurações do banco de dados com o config_manager.",
    response_model=PipelineConfigSyncResponse,
)
async def sync_pipeline_configs(request: Request, db: AsyncSession = Depends(get_db)):
    """Sincroniza configurações do banco com o config_manager."""
    user_info = simple_auth(request)

    try:
        logger.info(
            f"🔄 Sincronizando configurações do pipeline "
            f"para usuário: {user_info.get('preferred_username')}"
        )

        result = await db.execute(
            select(PipelineConfig).where(PipelineConfig.is_active == True)
        )
        configs = result.scalars().all()

        synced_configs = {}
        for config in configs:
            sync_data = {
                "model": config.model,
                "temperature": config.temperature / 100.0,
                "max_output_tokens": config.max_output_tokens,
                "thinking_budget": config.thinking_budget,
            }
            update_configuration(config.pipeline_type, sync_data)
            synced_configs[config.pipeline_type] = sync_data

        logger.info(f"✅ Configurações sincronizadas: {len(synced_configs)} pipelines")

        return {
            "status": "success",
            "message": f"Configurações de {len(synced_configs)} pipelines sincronizadas",
            "data": synced_configs,
        }

    except Exception as e:
        logger.error(f"❌ Erro ao sincronizar configurações: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno ao sincronizar configurações: {str(e)}",
        )


@router.post(
    "/reset",
    summary="Resetar configurações",
    description="Reseta todas as configurações para os valores padrão.",
    response_model=PipelineConfigSyncResponse,
)
async def reset_pipeline_configs(request: Request, db: AsyncSession = Depends(get_db)):
    """Reseta configurações para valores padrão."""
    user_info = simple_auth(request)

    try:
        logger.info(
            f"🔄 Resetando configurações do pipeline "
            f"para usuário: {user_info.get('preferred_username')}"
        )

        reset_to_defaults()

        await db.execute(update(PipelineConfig).values(is_active=False))
        await db.commit()

        default_configs = get_configurations()

        created_configs = {}
        for pipeline_type, config in default_configs.items():
            result = await db.execute(
                select(PipelineConfig).where(
                    PipelineConfig.pipeline_type == pipeline_type
                )
            )
            existing = result.scalar_one_or_none()

            if existing:
                await db.execute(
                    update(PipelineConfig)
                    .where(PipelineConfig.pipeline_type == pipeline_type)
                    .values(
                        model=config.get("model", "gemini-2.5-pro"),
                        temperature=int(config.get("temperature", 0.2) * 100),
                        max_output_tokens=config.get("max_output_tokens", 65536),
                        thinking_budget=config.get("thinking_budget", 2000),
                        is_active=True,
                        updated_by=user_info.get("preferred_username"),
                    )
                )
                logger.info(f"✅ Configuração atualizada: {pipeline_type}")
            else:
                new_config = PipelineConfig(
                    pipeline_type=pipeline_type,
                    model=config.get("model", "gemini-2.5-pro"),
                    temperature=int(config.get("temperature", 0.2) * 100),
                    max_output_tokens=config.get("max_output_tokens", 65536),
                    thinking_budget=config.get("thinking_budget", 2000),
                    created_by=user_info.get("preferred_username"),
                )
                db.add(new_config)
                logger.info(f"✅ Configuração criada: {pipeline_type}")

            created_configs[pipeline_type] = config

        await db.commit()

        logger.info(f"✅ Configurações resetadas: {len(created_configs)} pipelines")

        return {
            "status": "success",
            "message": f"Configurações resetadas para valores padrão",
            "data": created_configs,
        }

    except Exception as e:
        logger.error(f"❌ Erro ao resetar configurações: {e}")
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno do servidor",
        )
