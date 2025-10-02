import os
from functools import lru_cache
from typing import List

# --- INÍCIO DAS ADIÇÕES E CORREÇÕES ---
from cachetools import LRUCache
# Pydantic é usado pelo LangChain para validação
from pydantic.v1 import Field 
from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
# --- FIM DAS ADIÇÕES E CORREÇÕES ---

from langchain.retrievers.contextual_compression import ContextualCompressionRetriever
from langchain_cohere import CohereRerank

from ..logging_config import get_retriever_logger
from . import config_manager
from .default_configs import DEFAULT_RETRIEVER_CONFIGS
from .section import Section

logger = get_retriever_logger()


# ==============================================================================
# CLASSE WRAPPER DE CACHE (IMPLEMENTAÇÃO CORRIGIDA COM PYDANTIC)
# ==============================================================================
class CachedRetriever(BaseRetriever):
    """
    Wrapper que adiciona um cache LRU aos resultados de um retriever base,
    agora 100% compatível com a validação Pydantic do LangChain.
    """
    base_retriever: BaseRetriever
    
    # CORREÇÃO: Usamos Field com default_factory para inicializar o cache.
    # Isso diz ao Pydantic como criar o cache se ele não for fornecido.
    # exclude=True é uma boa prática para não incluir o cache ao serializar o objeto.
    cache: LRUCache = Field(
        default_factory=lambda: LRUCache(maxsize=512), exclude=True
    )

    # O método __init__ customizado não é mais necessário.

    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> List[Document]:
        """
        Verifica o cache manualmente usando a 'query' como chave.
        """
        if query in self.cache:
            logger.info(f"CACHE HIT (Resultado): Retornando do cache para a query: '{query[:50]}...'")
            return self.cache[query]

        logger.info(f"CACHE MISS (Resultado): Executando busca real para a query: '{query[:50]}...'")
        result = self.base_retriever.get_relevant_documents(
            query, callbacks=run_manager.get_child()
        )
        self.cache[query] = result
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
    """
    Obtém uma instância de retriever para a seção especificada, usando cache
    para o objeto e para os resultados da query.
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
        
        if retriever_instance and not isinstance(retriever_instance, type(create_empty_retriever())):
             logger.info(
                f"✅ Objeto retriever para {section.value} obtido. Aplicando wrapper de cache de resultados."
            )
             # A chamada continua a mesma, mas agora não vai mais gerar o erro de validação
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
    Limpa o cache de OBJETOS retrievers.
    """
    logger.info("🧹 Limpando o cache de objetos retrievers...")
    get_retriever_for_section.cache_clear()