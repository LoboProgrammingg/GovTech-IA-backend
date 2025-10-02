import os
from functools import lru_cache
from typing import List

# Imports para o Re-ranker
from langchain.retrievers.contextual_compression import ContextualCompressionRetriever
from langchain_cohere import CohereRerank

# Imports de LangChain Core para o Wrapper de Cache
from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever

# Imports do seu projeto
from ..logging_config import get_retriever_logger
from . import config_manager
from .default_configs import DEFAULT_RETRIEVER_CONFIGS
from .section import Section

logger = get_retriever_logger()


class CachedRetriever(BaseRetriever):
    """
    Um wrapper que adiciona um cache LRU (Least Recently Used) aos resultados
    de um retriever base.
    """

    base_retriever: BaseRetriever

    @lru_cache(maxsize=1024)
    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> List[Document]:
        """
        Executa a busca de documentos e armazena o resultado em cache.
        A chave do cache é a `query`.
        """
        logger.info(
            f"CACHE MISS (Resultado): Executando busca real para a query: '{query[:60]}...'"
        )
        return self.base_retriever.get_relevant_documents(
            query, callbacks=run_manager.get_child()
        )


def create_empty_retriever() -> BaseRetriever:
    """Cria um retriever que sempre retorna uma lista vazia para evitar erros."""

    class EmptyRetriever(BaseRetriever):
        def _get_relevant_documents(
            self, query: str, *, run_manager: CallbackManagerForRetrieverRun
        ) -> List[Document]:
            return []

    return EmptyRetriever()


def create_retriever(
    vectorstore_getter,
    search_type="mmr",
    k=15,
    fetch_k=65,
    rerank_top_n=5,
    use_reranker=True,
) -> BaseRetriever:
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

        cohere_api_key = os.getenv("COHERE_API_KEY")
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
def get_retriever_for_section(section: Section) -> BaseRetriever:
    """
    Obtém uma instância de retriever para a seção especificada, aplicando
    dois níveis de cache:
    1. Cache de Objeto: Evita recriar o objeto retriever a cada chamada.
    2. Cache de Resultado: Evita reexecutar a mesma busca repetidamente.
    """
    logger.debug(f"🔍 Obtendo retriever para seção: {section.value}")

    if section not in DEFAULT_RETRIEVER_CONFIGS:
        logger.error(
            f"❌ Seção {section.value} não encontrada em DEFAULT_RETRIEVER_CONFIGS"
        )
        return create_empty_retriever()

    vectorstore_getter, default_config = DEFAULT_RETRIEVER_CONFIGS[section]

    try:
        config_data = config_manager.get_configuration(section)
        final_config = {**default_config, **(config_data or {})}

        retriever_instance = create_retriever(vectorstore_getter, **final_config)

        if not isinstance(retriever_instance, type(create_empty_retriever())):
            logger.info(
                f"✅ Objeto retriever para {section.value} obtido. Aplicando wrapper de cache de resultados."
            )
            return CachedRetriever(base_retriever=retriever_instance)
        else:
            return retriever_instance

    except Exception as e:
        logger.error(
            f"❌ Erro crítico ao obter retriever para {section.value}: {e}",
            exc_info=True,
        )
        return create_empty_retriever()


def clear_retriever_cache():
    """
    Limpa o cache de OBJETOS retrievers. Essencial para ser chamado após
    qualquer atualização de configuração via API.

    Atenção: Isso limpa o cache que armazena os objetos retriever, mas não
    limpa o cache de resultados de instâncias que já estão em uso. Para uma
    limpeza total do cache de resultados, a aplicação precisaria ser reiniciada.
    """
    logger.info("🧹 Limpando o cache de objetos retrievers...")
    get_retriever_for_section.cache_clear()
