import os
from functools import lru_cache
from typing import List

# --- INÍCIO DAS ADIÇÕES E CORREÇÕES FINAIS ---
from cachetools import LRUCache
# REMOVIDO: from pydantic.v1 import PrivateAttr
from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
# --- FIM DAS ADIÇÕES E CORREÇÕES FINAIS ---

from langchain.retrievers.contextual_compression import ContextualCompressionRetriever
from langchain_cohere import CohereRerank

from ..logging_config import get_retriever_logger
from . import config_manager
from .default_configs import DEFAULT_RETRIEVER_CONFIGS
from .section import Section

logger = get_retriever_logger()


# ==============================================================================
# CLASSE WRAPPER DE CACHE (IMPLEMENTAÇÃO CORRIGIDA E ROBUSTA)
# ==============================================================================
class CachedRetriever(BaseRetriever):
    """
    Wrapper que adiciona um cache LRU aos resultados.

    A inicialização do cache é feita no construtor (__init__) para garantir
    que cada instância tenha seu próprio cache, evitando o erro de tipo
    causado pelo uso incorreto de PrivateAttr.
    """
    base_retriever: BaseRetriever
    
    # Declaramos o atributo aqui para type hinting, mas ele será inicializado no __init__.
    _cache: LRUCache

    def __init__(self, **data):
        """
        Construtor que inicializa o retriever base e o cache LRU privado.
        """
        super().__init__(**data)
        # CORREÇÃO: Inicializamos o cache aqui.
        # Isso garante que self._cache seja uma instância real de LRUCache.
        self._cache = LRUCache(maxsize=512)

    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> List[Document]:
        """
        Verifica o cache privado (self._cache) usando a 'query' como chave.
        Agora 'self._cache' é um objeto LRUCache real, suportando o operador 'in'.
        """
        if query in self._cache:
            logger.info(f"CACHE HIT: Retornando do cache para a query: '{query[:50]}...'")
            return self._cache[query]

        logger.info(f"CACHE MISS: Executando busca real para a query: '{query[:50]}...'")
        result = self.base_retriever.get_relevant_documents(
            query, callbacks=run_manager.get_child()
        )
        self._cache[query] = result
        return result


# ==============================================================================
# FUNÇÕES DE CRIAÇÃO DO RETRIEVER (BASE FUNCIONAL)
# ==============================================================================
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
    # (Esta função permanece exatamente a mesma)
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
        cohere_api_key = os.getenv("COHERE_API_KEY", "amGaKiz0fk4n3otleCw0LdzLir1DEtVLw3xtsjPF")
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


# ==============================================================================
# FUNÇÃO PRINCIPAL COM INTEGRAÇÃO DO CACHE
# ==============================================================================
@lru_cache(maxsize=len(Section) * 2)
def get_retriever_for_section(section: Section) -> BaseRetriever:
    # (Esta função permanece exatamente a mesma)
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
        
        if retriever_instance and not isinstance(retriever_instance, type(create_empty_retriever())):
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
    # (Esta função permanece exatamente a mesma)
    logger.info("🧹 Limpando o cache de objetos retrievers...")
    get_retriever_for_section.cache_clear()
