import os
from typing import List

from dotenv import find_dotenv, load_dotenv
from langchain_community.vectorstores import PGVector
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings

_ = load_dotenv(find_dotenv())

VECTORSTORE_DIR = os.path.join("database", "vector_data")


def validate_env_variable(var_name: str) -> str:
    value = os.getenv(var_name)
    if not value:
        raise ValueError(f"A variável de ambiente '{var_name}' não está definida.")
    return value


print("--- Carregando modelo de embedding do Gemini... ---")
try:
    gemini_api_key = validate_env_variable("GEMINI_API_KEY")
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/embedding-001", google_api_key=gemini_api_key
    )
    print("✅ Modelo de embedding do Gemini carregado com sucesso.")
except Exception as e:
    print(f"❌ Falha crítica ao carregar o modelo de embedding do Gemini: {e}")
    embeddings = None


def get_connection_string() -> str:
    database_url = validate_env_variable("DATABASE_URL")
    if database_url.startswith("postgresql+asyncpg://"):
        database_url = database_url.replace("postgresql+asyncpg://", "postgresql://")
    return database_url


def get_collection_name(name: str) -> str:
    return f"collection_{name}"


def create_vectorstore(chunks: List[Document], collection_name: str):
    if not embeddings:
        raise RuntimeError("O modelo de embedding não foi carregado.")

    print(f"   - Criando vectorstore PostgreSQL com {len(chunks)} chunks...")
    connection_string = get_connection_string()

    try:
        db = PGVector.from_documents(
            documents=chunks,
            embedding=embeddings,
            collection_name=collection_name,
            connection_string=connection_string,
            pre_delete_collection=True,
        )
        print(f"   - Vectorstore salvo no PostgreSQL: {collection_name}")
    except Exception as e:
        print(f"   - ❌ Erro ao criar vectorstore: {e}")
        raise


def load_vectorstore(collection_name: str):
    if not embeddings:
        raise RuntimeError("O modelo de embedding não foi carregado.")

    try:
        connection_string = get_connection_string()
        return PGVector(
            collection_name=collection_name,
            connection_string=connection_string,
            embedding_function=embeddings,
        )
    except Exception as e:
        print(f"   - ⚠️ Vectorstore '{collection_name}' não encontrado: {e}")
        return None


def get_iniciativas_vectorstore():
    return load_vectorstore(get_collection_name("iniciativas"))


def get_iesgo_vectorstore():
    return load_vectorstore(get_collection_name("iesgo"))


def get_imgg_vectorstore():
    return load_vectorstore(get_collection_name("imgg"))


def get_indicadores_vectorstore():
    return load_vectorstore(get_collection_name("indicadores"))


def get_diagnostico_imgg_vectorstore():
    return load_vectorstore(get_collection_name("diagnostico_imgg"))


def get_diagnostico_iesgo_vectorstore():
    return load_vectorstore(get_collection_name("diagnostico_iesgo"))


def get_oms_vectorstore():
    return load_vectorstore(get_collection_name("oms_unidade"))


def get_padroes_vectorstore():
    return load_vectorstore(get_collection_name("padroes"))


def get_pta_vectorstore():
    return load_vectorstore(get_collection_name("pta_descricao"))


def get_riscos_vectorstore():
    return load_vectorstore(get_collection_name("riscos"))


def get_estatuto_social_vectorstore():
    return load_vectorstore(get_collection_name("estatuto_social"))


def get_estrutura_processos_vectorstore():
    return load_vectorstore(get_collection_name("estrutura_processos"))


def get_regimento_interno_vectorstore():
    return load_vectorstore(get_collection_name("regimento_interno"))


def get_gerentes_vectorstore():
    return load_vectorstore(get_collection_name("colaborador_unidade"))


def get_colaborador_unidade_vectorstore():
    return load_vectorstore(get_collection_name("colaborador_unidade"))


def list_available_vectorstores() -> List[str]:
    try:
        connection_string = get_connection_string()
        db = PGVector(
            collection_name="temp",
            connection_string=connection_string,
            embedding_function=embeddings,
        )

        collections = db.get_collections()
        return [
            col.name.replace("collection_", "")
            for col in collections
            if col.name.startswith("collection_")
        ]
    except Exception as e:
        print(f"Erro ao listar vectorstores: {e}")
        return []
