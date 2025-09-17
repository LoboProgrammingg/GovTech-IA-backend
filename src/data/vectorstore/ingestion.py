import os
import random
import time

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import UnstructuredMarkdownLoader

from ..logging_config import get_ingestion_logger
from .metadata_split.markdown_diagnostico_iesgo import (
    process_diagnostico_iesgo_markdown,
)
from .metadata_split.markdown_diagnostico_imgg import process_diagnostico_imgg_markdown
from .metadata_split.markdown_gerente import process_gerentes_markdown
from .metadata_split.markdown_iesgo import process_iesgo_markdown
from .metadata_split.markdown_imgg import process_imgg_markdown
from .metadata_split.markdown_indicadores import process_indicadores_markdown
from .metadata_split.markdown_padroes import process_padroes_markdown
from .metadata_split.markdown_processor_estatuto_social import process_estatuto_markdown
from .metadata_split.markdown_processor_estrutura import process_estrutura_markdown
from .metadata_split.markdown_processor_iniciativas import process_iniciativas_markdown
from .metadata_split.markdown_processor_oms import process_oms_markdown
from .metadata_split.markdown_processor_pta import process_pta_markdown
from .metadata_split.markdown_regimento import process_regimento_markdown
from .metadata_split.markdown_riscos import process_riscos_markdown
from .vectorstore_handler import create_vectorstore, get_collection_name

logger = get_ingestion_logger()

DOCUMENTATION_DIR = "docs"

RATE_LIMIT_DELAY = 10
MAX_RETRIES = 3
RETRY_DELAY_BASE = 15

PROCESSOR_MAP = {
    "colaborador_unidade_structured.md": process_gerentes_markdown,
    "indicadores_structured.md": process_indicadores_markdown,
    "padroes.md": process_padroes_markdown,
    "estatuto_social_structured.md": process_estatuto_markdown,
    "estrutura_processos_structured.md": process_estrutura_markdown,
    "Iniciativas.md": process_iniciativas_markdown,
    "oms_unidade.md": process_oms_markdown,
    "pta_descricao_structured.md": process_pta_markdown,
    "regimento_interno_structured.md": process_regimento_markdown,
    "riscos_structured.md": process_riscos_markdown,
    "diagnostico_iesgo_structured.md": process_diagnostico_iesgo_markdown,
    "diagnostico_imgg_structured.md": process_diagnostico_imgg_markdown,
    "iesgo_structured.md": process_iesgo_markdown,
    "imgg_structured.md": process_imgg_markdown,
}


def discover_markdown_files() -> list[str]:
    docs_path = os.path.join(DOCUMENTATION_DIR)
    files = [
        os.path.join(docs_path, f) for f in os.listdir(docs_path) if f.endswith(".md")
    ]
    return files


def create_vectorstore_with_retry(chunks, collection_name):
    """Cria vectorstore com retry e rate limiting para lidar com quota limits."""
    for attempt in range(MAX_RETRIES):
        try:
            logger.info(
                f"🗄️ Tentativa {attempt + 1} de criar vectorstore: {collection_name}"
            )

            if attempt > 0:
                delay = RETRY_DELAY_BASE * (2**attempt) + random.uniform(5, 15)
                logger.info(
                    f"⏳ Aguardando {delay:.2f}s antes da tentativa {attempt + 1}"
                )
                time.sleep(delay)
            else:
                time.sleep(RATE_LIMIT_DELAY)

            result = create_vectorstore(chunks, collection_name)
            if result == "skipped":
                return "skipped"
            logger.info(f"✅ Vectorstore criado com sucesso: {collection_name}")
            return "created"

        except Exception as e:
            error_msg = str(e)
            logger.error(
                f"❌ Erro na tentativa {attempt + 1} para {collection_name}: {e}"
            )

            if "429" in error_msg or "quota" in error_msg.lower():
                if attempt < MAX_RETRIES - 1:
                    logger.warning(
                        "⏳ Quota excedida, aguardando antes da próxima tentativa"
                    )
                    continue
                else:
                    logger.error(
                        f"❌ Quota excedida após {MAX_RETRIES} tentativas para {collection_name}"
                    )
                    return "failed"
            else:
                logger.error(
                    f"❌ Erro não relacionado à quota, não tentando novamente: {e}"
                )
                return "failed"

    return "failed"


def force_recreate_vectorstore_with_retry(chunks, collection_name):
    """Força a recriação de vectorstore com retry e rate limiting."""
    for attempt in range(MAX_RETRIES):
        try:
            logger.info(
                f"🗄️ Tentativa {attempt + 1} de recriar vectorstore: {collection_name}"
            )

            if attempt > 0:
                delay = RETRY_DELAY_BASE * (2**attempt) + random.uniform(5, 15)
                logger.info(
                    f"⏳ Aguardando {delay:.2f}s antes da tentativa {attempt + 1}"
                )
                time.sleep(delay)
            else:
                time.sleep(RATE_LIMIT_DELAY)

            from .vectorstore_handler import force_create_vectorstore

            force_create_vectorstore(chunks, collection_name)
            logger.info(f"✅ Vectorstore recriado com sucesso: {collection_name}")
            return "created"

        except Exception as e:
            error_msg = str(e)
            logger.error(
                f"❌ Erro na tentativa {attempt + 1} para {collection_name}: {e}"
            )

            if "429" in error_msg or "quota" in error_msg.lower():
                if attempt < MAX_RETRIES - 1:
                    logger.warning(
                        "⏳ Quota excedida, aguardando antes da próxima tentativa"
                    )
                    continue
                else:
                    logger.error(
                        f"❌ Quota excedida após {MAX_RETRIES} tentativas para {collection_name}"
                    )
                    return "failed"
            else:
                logger.error(
                    f"❌ Erro não relacionado à quota, não tentando novamente: {e}"
                )
                return "failed"

    return "failed"


def process_and_ingest_documents():
    logger.info("🚀 Iniciando processo de reindexação para PostgreSQL...")

    markdown_files = discover_markdown_files()
    if not markdown_files:
        logger.warning(
            "🟡 Nenhum documento para processar. Processo de reindexação concluído"
        )
        return {
            "status": "success",
            "message": "Nenhum documento encontrado para processar.",
        }

    logger.info(f"📚 Encontrados {len(markdown_files)} documentos para processar")

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)

    successful_creations = 0
    failed_creations = 0
    existing_collections = 0

    for file_path in markdown_files:
        try:
            file_name = os.path.basename(file_path)
            collection_name = get_collection_name(
                os.path.splitext(file_name)[0].lower().replace("_structured", "")
            )

            logger.info(
                f"📄 Processando '{file_name}' para o collection '{collection_name}'..."
            )

            chunks = []
            if file_name in PROCESSOR_MAP:
                processor_func = PROCESSOR_MAP[file_name]
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                chunks = processor_func(content, file_path)
            else:
                loader = UnstructuredMarkdownLoader(file_path, mode="elements")
                docs = loader.load()
                chunks = text_splitter.split_documents(docs)

            if not chunks:
                logger.warning(f"🟡 Nenhum chunk gerado para '{file_name}'. Pulando")
                continue

            result = create_vectorstore_with_retry(chunks, collection_name)
            if result == "created":
                successful_creations += 1
                logger.info(
                    f"✅ Collection para '{collection_name}' criado com sucesso"
                )
            elif result == "skipped":
                existing_collections += 1
                logger.info(
                    f"🔄 Collection para '{collection_name}' já existia, pulado"
                )
            elif result == "failed":
                failed_creations += 1
                logger.error(f"❌ Falha ao criar collection para '{collection_name}'")

        except Exception as e:
            failed_creations += 1
            logger.error(f"❌ Erro ao processar o arquivo '{file_path}': {e}")

    logger.info("🎉 Processo de reindexação para PostgreSQL concluído!")
    logger.info(
        f"📊 Resumo: {successful_creations} criados, "
        f"{existing_collections} já existiam, {failed_creations} falhas"
    )

    return {
        "status": "success",
        "message": (
            f"Processo concluído. {successful_creations} vectorstores criados, "
            f"{existing_collections} já existiam, {failed_creations} falhas."
        ),
        "successful_creations": successful_creations,
        "existing_collections": existing_collections,
        "failed_creations": failed_creations,
    }


def process_and_ingest_documents_force():
    """Força a recriação de todos os vectorstores, mesmo se já existirem."""
    logger.info("🚀 Iniciando processo de reindexação forçada para PostgreSQL...")

    markdown_files = discover_markdown_files()
    if not markdown_files:
        logger.warning(
            "🟡 Nenhum documento para processar. Processo de reindexação concluído"
        )
        return {
            "status": "success",
            "message": "Nenhum documento encontrado para processar.",
        }

    logger.info(f"📚 Encontrados {len(markdown_files)} documentos para processar")

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)

    successful_creations = 0
    failed_creations = 0

    for file_path in markdown_files:
        try:
            file_name = os.path.basename(file_path)
            collection_name = get_collection_name(
                os.path.splitext(file_name)[0].lower().replace("_structured", "")
            )

            logger.info(
                f"📄 Processando '{file_name}' para o collection '{collection_name}'..."
            )

            chunks = []
            if file_name in PROCESSOR_MAP:
                processor_func = PROCESSOR_MAP[file_name]
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                chunks = processor_func(content, file_path)
            else:
                loader = UnstructuredMarkdownLoader(file_path, mode="elements")
                docs = loader.load()
                chunks = text_splitter.split_documents(docs)

            if not chunks:
                logger.warning(f"🟡 Nenhum chunk gerado para '{file_name}'. Pulando")
                continue

            result = force_recreate_vectorstore_with_retry(chunks, collection_name)
            if result == "created":
                successful_creations += 1
                logger.info(
                    f"✅ Collection para '{collection_name}' recriado com sucesso"
                )
            elif result == "failed":
                failed_creations += 1
                logger.error(f"❌ Falha ao recriar collection para '{collection_name}'")

        except Exception as e:
            failed_creations += 1
            logger.error(f"❌ Erro ao processar o arquivo '{file_path}': {e}")

    logger.info("🎉 Processo de reindexação forçada para PostgreSQL concluído!")
    logger.info(
        f"📊 Resumo: {successful_creations} recriados, {failed_creations} falhas"
    )

    return {
        "status": "success",
        "message": f"Processo de recriação concluído. {successful_creations} vectorstores recriados, {failed_creations} falhas.",
        "successful_creations": successful_creations,
        "failed_creations": failed_creations,
    }
