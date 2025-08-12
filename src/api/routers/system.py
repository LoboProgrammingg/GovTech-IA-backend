from fastapi import APIRouter, BackgroundTasks, Depends, status

from ...data.vectorstore.ingestion import process_and_ingest_documents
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
