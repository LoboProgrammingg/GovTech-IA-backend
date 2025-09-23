import os
from typing import List

from dotenv import find_dotenv, load_dotenv
from langchain_community.vectorstores import PGVector
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from ..logging_config import get_vectorstore_logger

logger = get_vectorstore_logger()

_ = load_dotenv(find_dotenv())


def validate_env_variable(var_name: str) -> str:
    value = os.getenv(var_name)
    if not value:
        raise ValueError(f"A variável de ambiente '{var_name}' não está definida.")
    return value


logger.info("🔧 Carregando modelo de embedding do Gemini...")
try:
    gemini_api_key = validate_env_variable("GEMINI_API_KEY")
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/embedding-001", google_api_key=gemini_api_key
    )
    logger.info("✅ Modelo de embedding do Gemini carregado com sucesso")
except Exception as e:
    logger.error(f"❌ Falha crítica ao carregar o modelo de embedding do Gemini: {e}")
    embeddings = None


def get_connection_string() -> str:
    database_url = validate_env_variable("DATABASE_URL")
    if database_url.startswith("postgresql+asyncpg://"):
        database_url = database_url.replace("postgresql+asyncpg://", "postgresql://")

    if os.path.exists("/.dockerenv"):
    if os.path.exists("/.dockerenv"):
        # Em container Docker, usar db:5432
        if "localhost:5433" in database_url:
            database_url = database_url.replace("localhost:5433", "db:5432")
        elif "127.0.0.1:5433" in database_url:
            database_url = database_url.replace("127.0.0.1:5433", "db:5432")
    else:
        # Em desenvolvimento local, usar localhost:5433
        if "db:5432" in database_url:
            database_url = database_url.replace("db:5432", "localhost:5433")

    if "?" not in database_url:
        database_url += "?application_name=langchain_pgvector"
    else:
        database_url += "&application_name=langchain_pgvector"

    return database_url


def get_collection_name(name: str) -> str:
    return f"collection_{name}"


def collection_exists(collection_name: str) -> bool:
    """Verifica se um collection já existe no banco de dados."""
    try:
        connection_string = get_connection_string()
        db = PGVector(
            collection_name=collection_name,
            connection_string=connection_string,
            embedding_function=embeddings,
        )

        try:
            db.similarity_search("test", k=1)
            return True
        except Exception:
            return False
    except Exception as e:
        logger.warning(
            f"⚠️ Erro ao verificar se collection '{collection_name}' existe: {e}"
        )
        return False


def create_vectorstore(chunks: List[Document], collection_name: str) -> str:
    if not embeddings:
        raise RuntimeError("O modelo de embedding não foi carregado.")

    if collection_exists(collection_name):
        logger.info(f"🔄 Collection '{collection_name}' já existe. Pulando criação...")
        return "skipped"

    logger.info(f"🗄️ Criando vectorstore PostgreSQL com {len(chunks)} chunks...")
    connection_string = get_connection_string()

    cleaned_chunks = []
    for i, chunk in enumerate(chunks):
        try:
            if hasattr(chunk, "page_content"):
                content = chunk.page_content
                if isinstance(content, bytes):
                    content = content.decode("utf-8", errors="replace")
                elif isinstance(content, str):
                    content = content.encode("utf-8", errors="replace").decode("utf-8")

                cleaned_chunk = Document(page_content=content, metadata=chunk.metadata)
                cleaned_chunks.append(cleaned_chunk)
            else:
                logger.warning(f"⚠️ Chunk {i} não tem page_content, pulando...")
        except Exception as e:
            logger.error(f"❌ Erro ao processar chunk {i}: {e}")
            continue

    if not cleaned_chunks:
        logger.error("❌ Nenhum chunk válido encontrado após limpeza")
        raise ValueError("Nenhum chunk válido para criar vectorstore")

    logger.info(f"✅ {len(cleaned_chunks)} chunks limpos e prontos para inserção")

    try:
        db = PGVector.from_documents(
            documents=cleaned_chunks,
            embedding=embeddings,
            collection_name=collection_name,
            connection_string=connection_string,
            pre_delete_collection=False,
        )
        logger.info(f"✅ Vectorstore salvo no PostgreSQL: {collection_name}")
        return "created"
    except Exception as e:
        logger.error(f"❌ Erro ao criar vectorstore: {e}")
        raise


def force_create_vectorstore(chunks: List[Document], collection_name: str) -> str:
    """Força a criação de um vectorstore, mesmo se já existir."""
    if not embeddings:
        raise RuntimeError("O modelo de embedding não foi carregado.")

    logger.info(
        f"🗄️ Forçando criação do vectorstore PostgreSQL com {len(chunks)} chunks..."
    )
    connection_string = get_connection_string()

    cleaned_chunks = []
    for i, chunk in enumerate(chunks):
        try:
            if hasattr(chunk, "page_content"):
                content = chunk.page_content
                if isinstance(content, bytes):
                    content = content.decode("utf-8", errors="replace")
                elif isinstance(content, str):
                    content = content.encode("utf-8", errors="replace").decode("utf-8")

                cleaned_chunk = Document(page_content=content, metadata=chunk.metadata)
                cleaned_chunks.append(cleaned_chunk)
            else:
                logger.warning(f"⚠️ Chunk {i} não tem page_content, pulando...")
        except Exception as e:
            logger.error(f"❌ Erro ao processar chunk {i}: {e}")
            continue

    if not cleaned_chunks:
        logger.error("❌ Nenhum chunk válido encontrado após limpeza")
        raise ValueError("Nenhum chunk válido para criar vectorstore")

    logger.info(f"✅ {len(cleaned_chunks)} chunks limpos e prontos para inserção")

    try:
        db = PGVector.from_documents(
            documents=cleaned_chunks,
            embedding=embeddings,
            collection_name=collection_name,
            connection_string=connection_string,
            pre_delete_collection=True,  # Força a recriação
        )
        logger.info(f"✅ Vectorstore recriado no PostgreSQL: {collection_name}")
        return "created"
    except Exception as e:
        logger.error(f"❌ Erro ao recriar vectorstore: {e}")
        raise


def load_vectorstore(collection_name: str):
    if not embeddings:
        logger.error("❌ Modelo de embedding não foi carregado")
        raise RuntimeError("O modelo de embedding não foi carregado.")

    try:
        connection_string = get_connection_string()

        vectorstore = PGVector(
            collection_name=collection_name,
            connection_string=connection_string,
            embedding_function=embeddings,
        )
        return vectorstore
    except Exception as e:
        logger.error(f"❌ Vectorstore '{collection_name}' não encontrado: {e}")
        return None


def get_iniciativas_vectorstore():
    return load_vectorstore("collection_iniciativas")


def get_regimento_vectorstore():
    return load_vectorstore("collection_regimento_interno")


def get_indicadores_vectorstore():
    return load_vectorstore("collection_indicadores")


def get_oms_vectorstore():
    return load_vectorstore("collection_oms_unidade")


def get_riscos_vectorstore():
    return load_vectorstore("collection_riscos")


def get_pta_vectorstore():
    return load_vectorstore("collection_pta_descricao")


def get_padroes_vectorstore():
    return load_vectorstore("collection_padroes")


def get_colaborador_vectorstore():
    return load_vectorstore("collection_colaborador_unidade")


def get_estatuto_vectorstore():
    return load_vectorstore("collection_estatuto_social")


def get_iesgo_vectorstore():
    return load_vectorstore("collection_iesgo")


def get_imgg_vectorstore():
    return load_vectorstore("collection_imgg")


def get_estrutura_processos_vectorstore():
    return load_vectorstore("collection_estrutura_processos")


def get_diagnostico_iesgo_vectorstore():
    return load_vectorstore("collection_diagnostico_iesgo")


def get_diagnostico_imgg_vectorstore():
    return load_vectorstore("collection_diagnostico_imgg")


def list_available_vectorstores() -> List[str]:
    """Lista os vectorstores disponíveis baseado nos arquivos de documentação."""
    try:
        known_collections = [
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

        existing_collections = []
        for collection in known_collections:
            collection_name = f"collection_{collection}"
            if collection_exists(collection_name):
                existing_collections.append(collection)

        logger.info(f"✅ Vectorstores disponíveis: {len(existing_collections)}")
        return existing_collections
    except Exception as e:
        logger.error(f"❌ Erro ao listar vectorstores: {e}")
        return []
