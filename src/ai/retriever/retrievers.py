import os
from functools import lru_cache

# Imports para o Re-ranker
from langchain.retrievers.contextual_compression import ContextualCompressionRetriever
from langchain_cohere import CohereRerank

from ..logging_config import get_retriever_logger
# O config_manager não é mais necessário para a lógica de criação, apenas para limpar o cache.
from . import config_manager
from .default_configs import DEFAULT_RETRIEVER_CONFIGS
from .section import Section

logger = get_retriever_logger()


def create_empty_retriever():
    """Cria um retriever que sempre retorna uma lista vazia para evitar erros."""

    class EmptyRetriever:
        def invoke(self, query):
            return []

        async def ainvoke(self, query):
            return []

        def get_relevant_documents(self, query):
            return self.invoke(query)

        async def aget_relevant_documents(self, query):
            return await self.ainvoke(query)

    return EmptyRetriever()


def create_retriever(
    vectorstore_getter,
    search_type="mmr",
    k=20,
    fetch_k=65,
    rerank_top_n=8,
    use_reranker=True,
):
    """
    Cria uma instância de retriever otimizada, com reranker opcional.
    """
    try:
        vectorstore = vectorstore_getter()
        if vectorstore is None:
            logger.warning(
                f"⚠️ Vectorstore retornou None para {vectorstore_getter.__name__}. Retornando retriever vazio."
            )
            return create_empty_retriever()

        base_retriever = vectorstore.as_retriever(
            search_type=search_type,
            search_kwargs={"k": k, "fetch_k": fetch_k, "lambda_mult": 0.8},
        )

        if not use_reranker:
            logger.info(
                f"✅ Retriever base criado para {vectorstore_getter.__name__} (sem reranker)."
            )
            return base_retriever

        cohere_api_key = os.getenv(
            "COHERE_API_KEY", "amGaKiz0fk4n3otleCw0LdzLir1DEtVLw3xtsjPF"
        )

        if not cohere_api_key:
            logger.warning(
                "⚠️ COHERE_API_KEY não encontrada. Reranker desativado, usando retriever base."
            )
            return base_retriever

        compressor = CohereRerank(
            cohere_api_key=cohere_api_key,
            model="rerank-multilingual-v3.0",
            top_n=rerank_top_n,
        )

        compression_retriever = ContextualCompressionRetriever(
            base_compressor=compressor, base_retriever=base_retriever
        )

        logger.info(
            f"✅ Retriever com Re-ranker (top_n={rerank_top_n}) criado para {vectorstore_getter.__name__}."
        )
        return compression_retriever

    except Exception as e:
        logger.error(
            f"❌ Erro ao criar retriever para {vectorstore_getter.__name__}: {e}",
            exc_info=True,
        )
        return create_empty_retriever()


@lru_cache(maxsize=len(Section) * 2)
def get_retriever_for_section(section: Section):
    """
    Obtém uma instância de retriever para a seção especificada, usando cache.
    Esta é a única função que deve ser chamada de fora para obter um retriever.
    """
    logger.debug(f"🔍 Obtendo retriever para seção: {section.value}")

    if section not in DEFAULT_RETRIEVER_CONFIGS:
        logger.error(
            f"❌ Seção {section.value} não encontrada em DEFAULT_RETRIEVER_CONFIGS"
        )
        return create_empty_retriever()

    # Pega a função e o dicionário de configuração padrão
    vectorstore_getter, default_config = DEFAULT_RETRIEVER_CONFIGS[section]

    try:
        # --- AJUSTE APLICADO AQUI ---
        # A lógica de buscar e mesclar a configuração do config_manager foi removida.
        # Agora, a configuração final é sempre a configuração padrão do código.
        final_config = default_config
        
        retriever = create_retriever(vectorstore_getter, **final_config)
        
        if retriever:
            logger.info(
                f"✅ Retriever para {section.value} obtido com sucesso (usando config padrão do código)."
            )
        return retriever

    except Exception as e:
        logger.error(
            f"❌ Erro crítico ao obter retriever para {section.value}: {e}",
            exc_info=True,
        )
        return create_empty_retriever()


def clear_retriever_cache():
    """
    Limpa o cache de retrievers. Essencial para ser chamado após qualquer
    atualização de configuração via API para garantir que as novas
    configurações sejam aplicadas.
    """
    logger.info("🧹 Limpando o cache de todos os retrievers...")
    get_retriever_for_section.cache_clear()