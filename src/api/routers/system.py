from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status

from ...data.vectorstore.ingestion import (
    process_and_ingest_documents,
    process_and_ingest_documents_force,
)
from ...data.vectorstore.vectorstore_handler import list_available_vectorstores
from ..auth_utils import simple_auth
from ..dependencies import get_pipeline_multi_vs
from ..logging_config import get_system_logger
from ..schemas.system import ReindexResponse

logger = get_system_logger()

router = APIRouter(
    prefix="/system",
    tags=["System Operations"],
)


def reindex_and_clear_caches():
    logger.info("🚀 Iniciando tarefa de reindexação em background")
    process_and_ingest_documents()
    logger.info("✅ Tarefa de ingestão concluída")

    logger.info("🧹 Limpando caches da API em memória...")
    get_pipeline_multi_vs.cache_clear()
    logger.info("✅ Caches limpos. A API usará os novos dados na próxima requisição")
    logger.info("🎉 Tarefa de reindexação em background concluída")


def force_reindex_and_clear_caches():
    logger.info("🚀 Iniciando tarefa de reindexação forçada em background")
    process_and_ingest_documents_force()
    logger.info("✅ Tarefa de ingestão forçada concluída")

    logger.info("🧹 Limpando caches da API em memória...")
    get_pipeline_multi_vs.cache_clear()
    logger.info("✅ Caches limpos. A API usará os novos dados na próxima requisição")
    logger.info("🎉 Tarefa de reindexação forçada em background concluída")


@router.post(
    "/reindex",
    response_model=ReindexResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Disparar a reindexação da base de conhecimento",
    description="Dispara um processo assíncrono em background para recriar todos os vectorstores a partir dos arquivos encontrados no diretório `/documentation`.",
)
def trigger_reindexing(
    background_tasks: BackgroundTasks, user_info=Depends(simple_auth)
):
    logger.info(
        f"⚡ Endpoint de reindexação acionado por: {user_info.get('preferred_username')}"
    )
    background_tasks.add_task(reindex_and_clear_caches)
    return {
        "status": "accepted",
        "message": "O processo de reindexação foi iniciado em segundo plano. Verifique os logs do servidor para acompanhar o progresso.",
    }


@router.post(
    "/force-reindex",
    response_model=ReindexResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Disparar a reindexação forçada da base de conhecimento",
    description="Dispara um processo assíncrono em background para recriar todos os vectorstores a partir dos arquivos encontrados no diretório `/documentation`.",
)
def trigger_force_reindexing(
    background_tasks: BackgroundTasks, user_info=Depends(simple_auth)
):
    logger.info(
        f"⚡ Endpoint de reindexação forçada acionado por: {user_info.get('preferred_username')}"
    )
    background_tasks.add_task(force_reindex_and_clear_caches)
    return {
        "status": "accepted",
        "message": "O processo de reindexação forçada foi iniciado em segundo plano. Verifique os logs do servidor para acompanhar o progresso.",
    }


@router.get(
    "/vectorstore-status",
    summary="Verificar status dos vectorstores",
    description="Verifica o status de todos os vectorstores e retorna informações sobre documentos disponíveis.",
)
async def get_vectorstore_status(user_info=Depends(simple_auth)):
    logger.info(
        f"🔍 Status dos vectorstores solicitado por: {user_info.get('preferred_username')}"
    )
    
    try:
        # Get available vectorstores
        available_collections = list_available_vectorstores()
        
        # Check each vectorstore for document count
        vectorstore_status = {}
        
        for collection_name in available_collections:
            try:
                from ...data.vectorstore.vectorstore_handler import load_vectorstore
                vectorstore = load_vectorstore(f"collection_{collection_name}")
                
                if vectorstore:
                    # Try to get document count
                    try:
                        # This is a simple way to check if there are documents
                        # We'll try to get a small sample
                        sample_docs = vectorstore.similarity_search("test", k=1)
                        doc_count = len(sample_docs) if sample_docs else 0
                        status = "active" if doc_count > 0 else "empty"
                    except Exception as e:
                        logger.warning(f"⚠️ Erro ao verificar documentos em {collection_name}: {e}")
                        status = "error"
                        doc_count = 0
                else:
                    status = "not_found"
                    doc_count = 0
                
                vectorstore_status[collection_name] = {
                    "status": status,
                    "document_count": doc_count,
                    "collection_name": f"collection_{collection_name}"
                }
                
            except Exception as e:
                logger.error(f"❌ Erro ao verificar vectorstore {collection_name}: {e}")
                vectorstore_status[collection_name] = {
                    "status": "error",
                    "document_count": 0,
                    "collection_name": f"collection_{collection_name}",
                    "error": str(e)
                }
        
        # Check embedding model status
        try:
            from ...data.vectorstore.vectorstore_handler import embeddings
            embedding_status = "active" if embeddings else "not_loaded"
        except Exception as e:
            embedding_status = "error"
            logger.error(f"❌ Erro ao verificar modelo de embedding: {e}")
        
        return {
            "status": "success",
            "embedding_model": embedding_status,
            "total_collections": len(available_collections),
            "vectorstores": vectorstore_status,
            "available_collections": available_collections,
            "timestamp": "2025-08-26T14:17:00Z"
        }
        
    except Exception as e:
        logger.error(f"❌ Erro ao verificar status dos vectorstores: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao verificar status dos vectorstores: {str(e)}",
        )
