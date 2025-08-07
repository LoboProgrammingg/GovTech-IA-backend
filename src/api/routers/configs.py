from fastapi import APIRouter, HTTPException, Request, status
from fastapi.security import HTTPBearer

from ...ai.retriever.default_configs import DEFAULT_RETRIEVER_CONFIGS
from ...ai.retriever.section import Section
from ..auth_utils import simple_auth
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

security = HTTPBearer(auto_error=False)


@router.get(
    "/retrievers",
    summary="Listar configurações dos retrievers",
    description="Retorna todas as configurações dos retrievers com nome da collection, search_type, k, fetch_k, etc.",
    response_model=ConfigsListResponse,
)
async def list_retriever_configs(request: Request):
    """Lista todas as configurações dos retrievers."""
    user_info = simple_auth(request)

    try:
        logger.info(
            f"📋 Listando configurações dos retrievers para usuário: {user_info.get('preferred_username')}"
        )

        configs_list = []
        for section, (vectorstore_getter, config) in DEFAULT_RETRIEVER_CONFIGS.items():
            function_name = vectorstore_getter.__name__
            collection_name = function_name.replace("get_", "").replace(
                "_vectorstore", ""
            )

            config_info = {
                "section": section.value,
                "collection_name": collection_name,
                "search_type": config.get("search_type", "mmr"),
                "k": config.get("k", 5),
                "fetch_k": config.get("fetch_k", 20),
                "rerank_top_n": config.get("rerank_top_n", 2),
                "use_reranker": config.get("use_reranker", True),
                "function_name": function_name,
            }
            configs_list.append(config_info)

        logger.info(f"✅ Configurações listadas: {len(configs_list)} retrievers")
        return {
            "status": "success",
            "message": f"Configurações de {len(configs_list)} retrievers encontradas",
            "data": configs_list,
        }

    except Exception as e:
        logger.error(f"❌ Erro ao listar configurações: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno ao listar configurações: {str(e)}",
        )


@router.get(
    "/retrievers/{section_name}",
    summary="Obter configuração específica do retriever",
    description="Retorna a configuração de um retriever específico por nome da seção.",
    response_model=ConfigResponse,
)
async def get_retriever_config(section_name: str, request: Request):
    """Obtém a configuração de um retriever específico."""
    user_info = simple_auth(request)

    try:
        logger.info(
            f"🔍 Buscando configuração do retriever: {section_name} para usuário: {user_info.get('preferred_username')}"
        )

        section = None
        for s in Section:
            if s.value.lower() == section_name.lower():
                section = s
                break

        if not section:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Seção '{section_name}' não encontrada",
            )

        if section not in DEFAULT_RETRIEVER_CONFIGS:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Configuração para seção '{section_name}' não encontrada",
            )

        vectorstore_getter, config = DEFAULT_RETRIEVER_CONFIGS[section]
        function_name = vectorstore_getter.__name__
        collection_name = function_name.replace("get_", "").replace("_vectorstore", "")

        config_info = {
            "section": section.value,
            "collection_name": collection_name,
            "search_type": config.get("search_type", "mmr"),
            "k": config.get("k", 5),
            "fetch_k": config.get("fetch_k", 20),
            "rerank_top_n": config.get("rerank_top_n", 2),
            "use_reranker": config.get("use_reranker", True),
            "function_name": function_name,
        }

        logger.info(f"✅ Configuração encontrada para: {section_name}")
        return {
            "status": "success",
            "message": f"Configuração encontrada para {section_name}",
            "data": config_info,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao buscar configuração: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno ao buscar configuração: {str(e)}",
        )


@router.put(
    "/retrievers/{section_name}",
    summary="Atualizar configuração do retriever",
    description="Atualiza a configuração de um retriever específico.",
    response_model=ConfigUpdateResponse,
)
async def update_retriever_config(
    section_name: str, config_update: RetrieverConfigUpdate, request: Request
):
    """Atualiza a configuração de um retriever específico."""
    user_info = simple_auth(request)

    try:
        logger.info(
            f"🔄 Atualizando configuração do retriever: {section_name} para usuário: {user_info.get('preferred_username')}"
        )
        logger.debug(f"📝 Dados de atualização: {config_update}")

        section = None
        for s in Section:
            if s.value.lower() == section_name.lower():
                section = s
                break

        if not section:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Seção '{section_name}' não encontrada",
            )

        if section not in DEFAULT_RETRIEVER_CONFIGS:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Configuração para seção '{section_name}' não encontrada",
            )

        vectorstore_getter, current_config = DEFAULT_RETRIEVER_CONFIGS[section]

        config_dict = config_update.dict(exclude_none=True)

        if not config_dict:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Nenhum campo válido fornecido para atualização",
            )

        updated_config = current_config.copy()
        updated_config.update(config_dict)

        DEFAULT_RETRIEVER_CONFIGS[section] = (vectorstore_getter, updated_config)

        function_name = vectorstore_getter.__name__
        collection_name = function_name.replace("get_", "").replace("_vectorstore", "")

        response_data = {
            "section": section.value,
            "collection_name": collection_name,
            "search_type": updated_config.get("search_type", "mmr"),
            "k": updated_config.get("k", 5),
            "fetch_k": updated_config.get("fetch_k", 20),
            "rerank_top_n": updated_config.get("rerank_top_n", 2),
            "use_reranker": updated_config.get("use_reranker", True),
            "function_name": function_name,
            "updated_fields": list(config_dict.keys()),
        }

        logger.info(f"✅ Configuração atualizada para: {section_name}")
        logger.debug(f"📝 Campos atualizados: {list(config_dict.keys())}")

        return {
            "status": "success",
            "message": f"Configuração atualizada com sucesso para {section_name}",
            "data": response_data,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao atualizar configuração: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno ao atualizar configuração: {str(e)}",
        )


@router.get(
    "/sections",
    summary="Listar seções disponíveis",
    description="Retorna todas as seções disponíveis para configuração.",
    response_model=SectionsListResponse,
)
async def list_available_sections(request: Request):
    """Lista todas as seções disponíveis."""
    user_info = simple_auth(request)

    try:
        logger.info(
            f"📋 Listando seções disponíveis para usuário: {user_info.get('preferred_username')}"
        )

        sections = [
            {
                "name": section.value,
                "display_name": section.value.replace("_", " ").title(),
                "has_config": section in DEFAULT_RETRIEVER_CONFIGS,
            }
            for section in Section
        ]

        logger.info(f"✅ Seções listadas: {len(sections)} seções")
        return {
            "status": "success",
            "message": f"{len(sections)} seções encontradas",
            "data": sections,
        }

    except Exception as e:
        logger.error(f"❌ Erro ao listar seções: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno ao listar seções: {str(e)}",
        )
