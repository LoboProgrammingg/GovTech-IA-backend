import os
from typing import List

from dotenv import find_dotenv, load_dotenv
from langchain_community.vectorstores import PGVector
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from ..logging_config import get_vectorstore_logger

logger = get_vectorstore_logger()

_ = load_dotenv(find_dotenv())

VECTORSTORE_DIR = os.path.join("database", "vector_data")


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

    # Detectar se está rodando fora do Docker (localhost) ou dentro (db)
    import os

    # Verificar se está dentro do container Docker
    if os.path.exists("/.dockerenv"):
        # Está dentro do Docker, usar db:5432
        database_url = database_url.replace("localhost:5433", "db:5432")
        logger.debug("🔍 Detectado: rodando dentro do Docker, usando db:5432")
    else:
        # Está fora do Docker, usar localhost:5433
        database_url = database_url.replace("db:5432", "localhost:5433")
        logger.debug("🔍 Detectado: rodando fora do Docker, usando localhost:5433")

    if "?" not in database_url:
        database_url += "?application_name=langchain_pgvector"
    else:
        database_url += "&application_name=langchain_pgvector"

    return database_url


def get_collection_name(name: str) -> str:
    return f"collection_{name}"


def create_vectorstore(chunks: List[Document], collection_name: str):
    if not embeddings:
        raise RuntimeError("O modelo de embedding não foi carregado.")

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
            pre_delete_collection=True,
        )
        logger.info(f"✅ Vectorstore salvo no PostgreSQL: {collection_name}")
    except Exception as e:
        logger.error(f"❌ Erro ao criar vectorstore: {e}")
        logger.error(
            f"❌ Connection string: {connection_string.replace('api_ia_mti', '***')}"
        )
        raise


def load_vectorstore(collection_name: str):
    if not embeddings:
        logger.error("❌ Modelo de embedding não foi carregado")
        raise RuntimeError("O modelo de embedding não foi carregado.")

    try:
        connection_string = get_connection_string()
        logger.debug(
            f"🔍 Carregando vectorstore '{collection_name}' com connection: {connection_string.replace('api_ia_mti', '***')}"
        )

        vectorstore = PGVector(
            collection_name=collection_name,
            connection_string=connection_string,
            embedding_function=embeddings,
        )
        logger.debug(f"✅ Vectorstore '{collection_name}' carregado com sucesso")
        return vectorstore
    except Exception as e:
        logger.error(f"❌ Vectorstore '{collection_name}' não encontrado: {e}")
        logger.error(f"❌ Tipo do erro: {type(e)}")
        return None


def get_iniciativas_vectorstore():
    return load_vectorstore("iniciativas")


def get_regimento_vectorstore():
    return load_vectorstore("regimento_interno")


def get_indicadores_vectorstore():
    return load_vectorstore("indicadores")


def get_oms_vectorstore():
    return load_vectorstore("oms_unidade")


def get_riscos_vectorstore():
    return load_vectorstore("riscos")


def get_pta_vectorstore():
    return load_vectorstore("pta_descricao")


def get_padroes_vectorstore():
    return load_vectorstore("padroes")


def get_colaborador_vectorstore():
    return load_vectorstore("colaborador_unidade")


def get_estatuto_vectorstore():
    return load_vectorstore("estatuto_social")


def get_iesgo_vectorstore():
    return load_vectorstore("iesgo")


def get_imgg_vectorstore():
    return load_vectorstore("imgg")


def get_estrutura_processos_vectorstore():
    return load_vectorstore("estrutura_processos")


def get_diagnostico_iesgo_vectorstore():
    return load_vectorstore("diagnostico_iesgo")


def get_diagnostico_imgg_vectorstore():
    return load_vectorstore("diagnostico_imgg")


def list_available_vectorstores() -> List[str]:
    try:
        logger.debug("📋 Listando vectorstores disponíveis...")
        connection_string = get_connection_string()
        db = PGVector(
            collection_name="temp",
            connection_string=connection_string,
            embedding_function=embeddings,
        )

        collections = db.get_collections()
        available_collections = [
            col.name.replace("collection_", "")
            for col in collections
            if col.name.startswith("collection_")
        ]
        logger.info(f"✅ Vectorstores disponíveis: {len(available_collections)}")
        logger.debug(f"📋 Lista: {available_collections}")
        return available_collections
    except Exception as e:
        logger.error(f"❌ Erro ao listar vectorstores: {e}")
        return []
