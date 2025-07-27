from fastapi import APIRouter, BackgroundTasks, Depends, status

from ...core.keycloak import require_roles
from ...data.vectorstore.ingestion import process_and_ingest_documents
from ..dependencies import get_pipeline_multi_vs
from ..schemas.system import ReindexResponse

router = APIRouter(
    prefix="/system",
    tags=["System Operations"],
    dependencies=[Depends(require_roles("admin"))],
)


def reindex_and_clear_caches():
    print("--- INICIANDO TAREFA DE REINDEXAÇÃO EM BACKGROUND ---")
    process_and_ingest_documents()
    print("--- TAREFA DE INGESTÃO CONCLUÍDA ---")

    print("🧹 Limpando caches da API em memória...")
    get_pipeline_multi_vs.cache_clear()
    print("✅ Caches limpos. A API usará os novos dados na próxima requisição.")
    print("--- TAREFA DE REINDEXAÇÃO EM BACKGROUND CONCLUÍDA ---")


@router.post(
    "/reindex",
    response_model=ReindexResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Disparar a reindexação da base de conhecimento",
    description="Dispara um processo assíncrono em background para recriar todos os vectorstores a partir dos arquivos encontrados no diretório `/documentation`.",
)
def trigger_reindexing(background_tasks: BackgroundTasks):
    print("⚡ Endpoint de reindexação acionado. Adicionando tarefa em background.")
    background_tasks.add_task(reindex_and_clear_caches)
    return {
        "status": "accepted",
        "message": "O processo de reindexação foi iniciado em segundo plano. Verifique os logs do servidor para acompanhar o progresso.",
    }
