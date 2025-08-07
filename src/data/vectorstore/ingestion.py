import os

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import UnstructuredMarkdownLoader

from ..logging_config import get_ingestion_logger
from .metadata_split.markdown_gerente import process_gerentes_markdown
from .metadata_split.markdown_indicadores import process_indicadores_markdown
from .metadata_split.markdown_padroes import process_padroes_markdown
from .metadata_split.markdown_processor_estatuto_social import process_estatuto_markdown
from .metadata_split.markdown_processor_estrutura import process_estrutura_markdown
from .metadata_split.markdown_processor_iniciativas import process_iniciativas_markdown
from .metadata_split.markdown_processor_oms import process_oms_markdown
from .metadata_split.markdown_processor_pta import process_pta_markdown
from .metadata_split.markdown_recursive import markdown_recursive_split
from .metadata_split.markdown_regimento import process_regimento_markdown
from .metadata_split.markdown_riscos import process_riscos_markdown
from .vectorstore_handler import create_vectorstore, get_collection_name

logger = get_ingestion_logger()

DOCUMENTATION_DIR = "docs"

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
    "diagnostico_imgg_structured.md": markdown_recursive_split,
    "diagnostico_iesgo_structured.md": markdown_recursive_split,
    "iesgo_structured.md": markdown_recursive_split,
    "imgg_structured.md": markdown_recursive_split,
}


def discover_markdown_files() -> list[str]:
    if not os.path.exists(DOCUMENTATION_DIR):
        logger.warning(f"⚠️ Diretório '{DOCUMENTATION_DIR}' não encontrado")
        return []

    files = [
        os.path.join(DOCUMENTATION_DIR, f)
        for f in os.listdir(DOCUMENTATION_DIR)
        if f.endswith(".md")
    ]
    logger.debug(f"📁 Arquivos markdown encontrados: {len(files)}")
    return files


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
                logger.debug(
                    f"🔧 Usando processador customizado: {processor_func.__name__}"
                )
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                chunks = processor_func(content, file_path)
                logger.debug(
                    f"📝 Processador customizado gerou {len(chunks)} documentos (chunks)"
                )
            else:
                logger.debug(
                    "🟡 Nenhum processador customizado mapeado. Usando carregador genérico"
                )
                loader = UnstructuredMarkdownLoader(file_path, mode="elements")
                docs = loader.load()
                chunks = text_splitter.split_documents(docs)
                logger.debug(
                    f"📝 Carregador genérico dividiu o documento em {len(chunks)} chunks"
                )

            if not chunks:
                logger.warning(f"🟡 Nenhum chunk gerado para '{file_name}'. Pulando")
                continue

            create_vectorstore(chunks, collection_name)

            logger.info(f"✅ Collection para '{collection_name}' criado com sucesso")

        except Exception as e:
            logger.error(f"❌ Erro ao processar o arquivo '{file_path}': {e}")

    logger.info("🎉 Processo de reindexação para PostgreSQL concluído com sucesso!")
    return {
        "status": "success",
        "message": f"{len(markdown_files)} documentos processados.",
    }
