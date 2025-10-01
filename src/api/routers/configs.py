from fastapi import APIRouter, Depends, HTTPException, status

# O config_manager ainda é usado para ATUALIZAR, mas não para LER as configs nos GETs
from ...ai.retriever import config_manager 
from ...ai.retriever.default_configs import DEFAULT_RETRIEVER_CONFIGS
from ...ai.retriever.retrievers import clear_retriever_cache
from ...ai.retriever.section import Section
from ...core.security import get_current_user
from ...data.vectorstore.vectorstore_handler import get_collection_name
from ..logging_config import get_configs_logger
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
    description="Retorna as configurações PADRÃO (do código) para cada retriever de seção.",
    response_model=ConfigsListResponse,
)
async def list_retriever_configs(current_user: dict = Depends(get_current_user)):
    """Retorna uma lista com as configurações padrão para cada seção do retriever."""
    try:
        logger.info(
            f"📋 Listando configurações PADRÃO dos retrievers para: {current_user.get('preferred_username')}"
        )

        all_configs_formatted = []

        # Itera sobre o dicionário de configurações padrão, que agora é a ÚNICA fonte de verdade.
        for section_enum, (getter_func, config_dict) in DEFAULT_RETRIEVER_CONFIGS.items():
            
            collection_base_name = section_enum.value
            if section_enum == Section.GERENTES:
                collection_base_name = "colaborador_unidade"

            formatted_config = {
                "section": section_enum.name,
                "collection_name": get_collection_name(collection_base_name),
                "function_name": getter_func.__name__,
                **config_dict  # Usa diretamente o config_dict do default_configs.py
            }
            all_configs_formatted.append(formatted_config)

        return {
            "status": "success",
            "message": f"Configurações padrão de {len(all_configs_formatted)} retrievers encontradas",
            "data": all_configs_formatted,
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
    description="Retorna a configuração PADRÃO de um retriever específico.",
    response_model=ConfigResponse,
)
async def get_retriever_config(
    section_name: str, current_user: dict = Depends(get_current_user)
):
    """Retorna a configuração padrão para uma seção específica do retriever."""
    try:
        try:
            section_enum = Section[section_name.upper()]
        except KeyError:
            raise HTTPException(
                status_code=404, detail=f"Seção '{section_name}' é inválida."
            )
            
        if section_enum not in DEFAULT_RETRIEVER_CONFIGS:
             raise HTTPException(
                status_code=404, detail=f"Configuração padrão para '{section_name}' não encontrada."
            )
            
        getter_func, default_config = DEFAULT_RETRIEVER_CONFIGS[section_enum]
        
        collection_base_name = section_enum.value
        if section_enum == Section.GERENTES:
            collection_base_name = "colaborador_unidade"
            
        response_data = {
            "section": section_enum.name,
            "collection_name": get_collection_name(collection_base_name),
            "function_name": getter_func.__name__,
            **default_config # Usa diretamente o default_config
        }

        return {
            "status": "success",
            "message": f"Configuração padrão encontrada para {section_name}",
            "data": response_data,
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
    """Atualiza a configuração para uma seção. Apenas os campos fornecidos serão alterados."""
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

        # A lógica de salvar a configuração no config_manager (seja em JSON ou DB) permanece.
        # A mudança é que os endpoints GET não vão mais ler daqui, mas o PUT continua salvando.
        updated_config = config_manager.update_configuration(section_enum, update_data)
        
        getter_func, _ = DEFAULT_RETRIEVER_CONFIGS[section_enum]
        
        collection_base_name = section_enum.value
        if section_enum == Section.GERENTES:
            collection_base_name = "colaborador_unidade"

        response_data = {
            "section": section_enum.name,
            "collection_name": get_collection_name(collection_base_name),
            "function_name": getter_func.__name__,
            **updated_config,
            "updated_fields": list(update_data.keys())
        }
        
        clear_retriever_cache()

        return {
            "status": "success",
            "message": f"Configuração para '{section_name}' atualizada e salva com sucesso. Será usada na próxima sessão.",
            "data": response_data,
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
    # Como não estamos mais lendo as configs salvas, o 'has_config' pode ser sempre False por enquanto
    sections = []
    for section in Section:
        sections.append({
            "name": section.name,
            "display_name": section.value.replace("_", " ").title(),
            "has_config": False # Simplificado para refletir que estamos ignorando configs salvas
        })
        
    return {
        "status": "success",
        "message": f"{len(sections)} seções encontradas",
        "data": sections,
    }