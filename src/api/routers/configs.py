from fastapi import APIRouter, Depends, HTTPException, status

from ...ai.retriever import config_manager
from ...ai.retriever.retrievers import clear_retriever_cache
from ...ai.retriever.section import Section
from ...core.security import get_current_user
from src.api.logging_config import get_configs_logger
from ..schemas.configs import (
    ConfigResponse,
    ConfigsListResponse,
    ConfigUpdateResponse,
    RetrieverConfigUpdate,
    SectionsListResponse,
)

logger = get_configs_logger()

router = APIRouter(
    prefix="/configs",
    tags=["Configurations"],
)


@router.get(
    "/retrievers",
    summary="Listar configurações dos retrievers",
    description="Retorna as configurações ATUAIS (do arquivo JSON) dos retrievers.",
    response_model=ConfigsListResponse,
)
async def list_retriever_configs(current_user: dict = Depends(get_current_user)):
    try:
        logger.info(
            f"📋 Listando configurações dos retrievers para: {current_user.get('preferred_username')}"
        )

        current_configs = config_manager.get_configurations()

        return {
            "status": "success",
            "message": f"Configurações de {len(current_configs)} retrievers encontradas",
            "data": current_configs,
        }

    except Exception as e:
        logger.error(f"❌ Erro ao listar configurações: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno ao listar configurações.",
        )


@router.get(
    "/retrievers/{section_name}",
    summary="Obter configuração específica do retriever",
    description="Retorna a configuração ATUAL de um retriever específico.",
    response_model=ConfigResponse,
)
async def get_retriever_config(
    section_name: str, current_user: dict = Depends(get_current_user)
):
    try:
        try:
            section_enum = Section[section_name.upper()]
        except KeyError:
            raise HTTPException(
                status_code=404, detail=f"Seção '{section_name}' é inválida."
            )

        config = config_manager.get_configuration(section_enum)
        if not config:
            raise HTTPException(
                status_code=404,
                detail=f"Configuração para '{section_name}' não encontrada.",
            )

        return {
            "status": "success",
            "message": f"Configuração encontrada para {section_name}",
            "data": config,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao buscar configuração: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno ao buscar configuração.",
        )


@router.put(
    "/retrievers/{section_name}",
    summary="Atualizar configuração do retriever",
    description="Atualiza e SALVA a configuração de um retriever específico.",
    response_model=ConfigUpdateResponse,
)
async def update_retriever_config(
    section_name: str,
    config_update: RetrieverConfigUpdate,
    current_user: dict = Depends(get_current_user),
):
    try:
        logger.info(
            f"🔄 Atualizando config de '{section_name}' por: {current_user.get('preferred_username')}"
        )

        try:
            section_enum = Section[section_name.upper()]
        except KeyError:
            raise HTTPException(
                status_code=404, detail=f"Seção '{section_name}' é inválida."
            )

        update_data = config_update.model_dump(exclude_unset=True)
        if not update_data:
            raise HTTPException(
                status_code=400, detail="Nenhum dado de atualização fornecido."
            )

        updated_config = config_manager.update_configuration(section_enum, update_data)
        if not updated_config:
            raise HTTPException(
                status_code=404, detail="Seção não encontrada para atualização."
            )

        clear_retriever_cache()

        return {
            "status": "success",
            "message": f"Configuração para '{section_name}' atualizada e salva com sucesso.",
            "data": {"updated_section": section_name, "new_config": updated_config},
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao atualizar configuração: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno ao atualizar a configuração.",
        )


@router.get(
    "/sections",
    summary="Listar seções disponíveis",
    response_model=SectionsListResponse,
)
async def list_available_sections(current_user: dict = Depends(get_current_user)):
    """Retorna todas as seções disponíveis para configuração."""
    sections = [
        {
            "name": section.name,  # Usar .name para o PUT, .value para display
            "display_name": section.value.replace("_", " ").title(),
        }
        for section in Section
    ]
    return {
        "status": "success",
        "message": f"{len(sections)} seções encontradas",
        "data": sections,
    }
