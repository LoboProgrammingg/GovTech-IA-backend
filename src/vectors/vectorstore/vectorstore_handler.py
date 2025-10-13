"""
Módulo para gerenciamento de Vectorstores com PGVector e Google Generative AI.

Este módulo encapsula a lógica para criar, carregar e listar coleções
de vetores armazenadas em um banco de dados PostgreSQL, utilizando o modelo
de embedding do Gemini.
"""

import os
from typing import List

from dotenv import find_dotenv, load_dotenv
from langchain_community.vectorstores import PGVector
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from ..logging_config import get_vectorstore_logger

logger = get_vectorstore_logger()
_ = load_dotenv(find_dotenv())

KNOWN_COLLECTIONS = [
    "iniciativas",
    "regimento_interno",
    "indicadores",
    "oms_unidade",
    "riscos",
    "pta_descricao",
    "padroes",
    "colaborador_unidade",
    "estatuto_social",
    "iesgo",
    "imgg",
    "estrutura_processos",
    "diagnostico_iesgo",
    "diagnostico_imgg",
]


def validate_env_variable(var_name: str) -> str:
    value = os.getenv(var_name)
    if not value:
        raise ValueError(f"A variável de ambiente '{var_name}' não está definida.")
    return value


logger.info("🔧 Carregando modelo de embedding do Gemini...")
try:
    GEMINI_API_KEY = validate_env_variable("GEMINI_API_KEY")
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key=GEMINI_API_KEY,
        task_type="retrieval_document",
    )
    logger.info(
        "✅ Modelo de embedding do Gemini (otimizado para RAG) carregado com sucesso"
    )
except Exception as e:
    logger.critical(f"❌ Falha crítica ao carregar o modelo de embedding do Gemini: {e}")
    embeddings = None


def get_connection_string() -> str:
    database_url = validate_env_variable("DATABASE_URL")
    if database_url.startswith("postgresql+asyncpg://"):
        database_url = database_url.replace("postgresql+asyncpg://", "postgresql://")

    if os.path.exists("/.dockerenv"):
        if "localhost:5433" in database_url:
            database_url = database_url.replace("localhost:5433", "db:5432")
        elif "127.0.0.1:5433" in database_url:
            database_url = database_url.replace("127.0.0.1:5433", "db:5432")
    else:
        if "db:5432" in database_url:
            database_url = database_url.replace("db:5432", "localhost:5433")

    separator = "&" if "?" in database_url else "?"
    database_url += f"{separator}application_name=langchain_pgvector"

    return database_url


def get_collection_name(name: str) -> str:
    return f"collection_{name}"


def _clean_and_prepare_chunks(chunks: List[Document]) -> List[Document]:
    cleaned_chunks = []
    for i, chunk in enumerate(chunks):
        try:
            if not hasattr(chunk, "page_content"):
                logger.warning(f"⚠️ Chunk {i} não tem page_content, pulando...")
                continue

            content = chunk.page_content
            if isinstance(content, bytes):
                content = content.decode("utf-8", errors="replace")

            content = content.encode("utf-8", errors="replace").decode("utf-8")
            cleaned_chunk = Document(page_content=content, metadata=chunk.metadata)
            cleaned_chunks.append(cleaned_chunk)

        except Exception as e:
            logger.error(f"❌ Erro ao processar chunk {i}: {e}")
            continue

    if not cleaned_chunks:
        logger.error("❌ Nenhum chunk válido encontrado após limpeza")
        raise ValueError("Nenhum chunk válido para criar vectorstore")

    logger.info(f"✅ {len(cleaned_chunks)} chunks limpos e prontos para inserção")
    return cleaned_chunks


def _execute_vectorstore_creation(
    chunks: List[Document], collection_name: str, pre_delete: bool
) -> str:
    if not embeddings:
        raise RuntimeError("O modelo de embedding não foi carregado.")

    cleaned_chunks = _clean_and_prepare_chunks(chunks)
    connection_string = get_connection_string()

    action = "recriado" if pre_delete else "criado"
    log_message_start = f"Forçando criação de" if pre_delete else "Criando"
    logger.info(
        f"🗄️ {log_message_start} vectorstore PostgreSQL com {len(cleaned_chunks)} chunks..."
    )

    try:
        PGVector.from_documents(
            documents=cleaned_chunks,
            embedding=embeddings,
            collection_name=collection_name,
            connection_string=connection_string,
            pre_delete_collection=pre_delete,
            use_jsonb=True,
        )
        logger.info(f"✅ Vectorstore {action} no PostgreSQL: {collection_name}")
        return "created"
    except Exception as e:
        logger.error(f"❌ Erro ao {action}r vectorstore: {e}")
        raise


def create_vectorstore(chunks: List[Document], collection_name: str) -> str:
    if collection_exists(collection_name):
        logger.info(f"🔄 Collection '{collection_name}' já existe. Pulando criação...")
        return "skipped"
    return _execute_vectorstore_creation(chunks, collection_name, pre_delete=False)


def force_create_vectorstore(chunks: List[Document], collection_name: str) -> str:
    return _execute_vectorstore_creation(chunks, collection_name, pre_delete=True)


def collection_exists(collection_name: str) -> bool:
    if not embeddings:
        logger.warning(
            "⚠️ Modelo de embedding não carregado, impossível verificar a coleção."
        )
        return False
    try:
        connection_string = get_connection_string()
        db = PGVector(
            collection_name=collection_name,
            connection_string=connection_string,
            embedding_function=embeddings,
            use_jsonb=True,
        )
        db.similarity_search("test", k=1)
        return True
    except Exception:
        return False


def load_vectorstore(collection_name: str) -> PGVector | None:
    if not embeddings:
        logger.error("❌ Modelo de embedding não foi carregado")
        raise RuntimeError("O modelo de embedding não foi carregado.")

    if not collection_exists(collection_name):
        logger.warning(
            f"⚠️ Vectorstore '{collection_name}' não encontrado ou inacessível."
        )
        return None

    try:
        connection_string = get_connection_string()
        vectorstore = PGVector(
            collection_name=collection_name,
            connection_string=connection_string,
            embedding_function=embeddings,
            use_jsonb=True,
        )
        return vectorstore
    except Exception as e:
        logger.error(f"❌ Erro ao carregar vectorstore '{collection_name}': {e}")
        return None


def get_iniciativas_vectorstore():
    return load_vectorstore(get_collection_name("iniciativas"))


def get_regimento_vectorstore():
    return load_vectorstore(get_collection_name("regimento_interno"))


def get_indicadores_vectorstore():
    return load_vectorstore(get_collection_name("indicadores"))


def get_oms_vectorstore():
    return load_vectorstore(get_collection_name("oms_unidade"))


def get_riscos_vectorstore():
    return load_vectorstore(get_collection_name("riscos"))


def get_pta_vectorstore():
    return load_vectorstore(get_collection_name("pta_descricao"))


def get_padroes_vectorstore():
    return load_vectorstore(get_collection_name("padroes"))


def get_colaborador_vectorstore():
    return load_vectorstore(get_collection_name("colaborador_unidade"))


def get_estatuto_vectorstore():
    return load_vectorstore(get_collection_name("estatuto_social"))


def get_iesgo_vectorstore():
    return load_vectorstore(get_collection_name("iesgo"))


def get_imgg_vectorstore():
    return load_vectorstore(get_collection_name("imgg"))


def get_estrutura_processos_vectorstore():
    return load_vectorstore(get_collection_name("estrutura_processos"))


def get_diagnostico_iesgo_vectorstore():
    return load_vectorstore(get_collection_name("diagnostico_iesgo"))


def get_diagnostico_imgg_vectorstore():
    return load_vectorstore(get_collection_name("diagnostico_imgg"))


def list_available_vectorstores() -> List[str]:
    try:
        existing_collections = [
            collection
            for collection in KNOWN_COLLECTIONS
            if collection_exists(get_collection_name(collection))
        ]
        logger.info(f"✅ Vectorstores disponíveis: {len(existing_collections)}")
        return existing_collections
    except Exception as e:
        logger.error(f"❌ Erro ao listar vectorstores: {e}")
        return []
