import os
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_google_genai import ChatGoogleGenerativeAI

from dotenv import load_dotenv
load_dotenv()


def setup_langsmith():
    """Configura o LangSmith globalmente para todo o pipeline."""
    langsmith_tracing = os.getenv("LANGSMITH_TRACING")
    langsmith_project = os.getenv("LANGSMITH_PROJECT")
    langsmith_api_key = os.getenv("LANGSMITH_API_KEY")
    langsmith_endpoint = os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")

    print("�� Configurando LangSmith...")
    print(f"   LANGSMITH_TRACING: {langsmith_tracing}")
    print(f"   LANGSMITH_PROJECT: {langsmith_project}")
    print(f"   LANGSMITH_API_KEY: {'Definida' if langsmith_api_key else 'NÃO DEFINIDA'}")
    print(f"   LANGSMITH_ENDPOINT: {langsmith_endpoint}")

    if langsmith_tracing == "true" and langsmith_api_key:
        print("✅ LangSmith tracing ATIVADO!")
        print(f"�� Projeto: {langsmith_project}")
        print(f"🔑 API Key: {langsmith_api_key[:15]}...")
        print(f"🌐 Endpoint: {langsmith_endpoint}")

        # Configurar variáveis do LangChain
        os.environ["LANGCHAIN_TRACING_V2"] = "true"
        os.environ["LANGCHAIN_ENDPOINT"] = langsmith_endpoint
        os.environ["LANGCHAIN_API_KEY"] = langsmith_api_key
        os.environ["LANGCHAIN_PROJECT"] = langsmith_project
        
        return True
    else:
        print("⚠️ LangSmith tracing NÃO ESTÁ ATIVO")
        if langsmith_tracing != "true":
            print(f"   ❌ LANGSMITH_TRACING não está definido como 'true'")
        if not langsmith_api_key:
            print(f"   ❌ LANGSMITH_API_KEY não está definida")
        return False

# Configurar LangSmith ao importar o módulo
LANGSMITH_ENABLED = setup_langsmith()

from ..logging_config import get_pipeline_logger
from ..memory.database_memory import database_memory_handler
from ..prompt.prompt_template import get_prompt_template
from ..retriever.retrievers import get_retriever_for_section
from ..retriever.section import Section
from . import config_manager
from .utils import (
    combine_contexts,
    combine_contexts_with_reflection,
    combine_contexts_with_web_search,
    combine_contexts_with_web_search_and_reflection,
    safe_invoke,
    validate_env_variable,
)

logger = get_pipeline_logger()


def create_pipeline_with_separated_vectorstores(
    use_web_search: bool = False, use_reflection: bool = False
):
    """Cria um pipeline de RAG que consulta todos os vectorstores em paralelo."""

    # Verificar se LangSmith está ativo
    if LANGSMITH_ENABLED:
        logger.info("�� LangSmith tracing está ativo para este pipeline")
    else:
        logger.warning("⚠️ LangSmith tracing não está ativo")

    config = config_manager.get_config("multi_vectorstore")

    retriever_map = {
        f"{s.name.lower()}_contexto": get_retriever_for_section(s) for s in Section
    }
    content_preparation_steps = {
        "pergunta": lambda x: x["pergunta"],
        "memoria": lambda x: x["memoria"],
    }
    for key, retriever in retriever_map.items():
        content_preparation_steps[key] = lambda x, r=retriever: safe_invoke(
            r, x["pergunta"]
        )

    content_preparation = RunnableParallel(content_preparation_steps)

    if use_web_search and use_reflection:
        logger.info("Criando pipeline COM web search E reflection")
        combine_contexts_step = content_preparation | (
            lambda x: combine_contexts_with_web_search_and_reflection(
                x, use_web_search=True, use_reflection=True
            )
        )
    elif use_web_search:
        logger.info("Criando pipeline COM web search")
        combine_contexts_step = content_preparation | (
            lambda x: combine_contexts_with_web_search(x, use_web_search=True)
        )
    elif use_reflection:
        logger.info("Criando pipeline COM reflection")
        combine_contexts_step = content_preparation | (
            lambda x: combine_contexts_with_reflection(x, use_reflection=True)
        )
    else:
        logger.info("Criando pipeline SEM web search e SEM reflection")
        combine_contexts_step = content_preparation | combine_contexts

    gemini_api_key = validate_env_variable("GEMINI_API_KEY")
    logger.debug(
        f"Configuração do modelo: {config['model']}, temperatura: {config['temperature']}"
    )

    core_rag_chain = (
        combine_contexts_step
        | get_prompt_template(use_json=True)
        | ChatGoogleGenerativeAI(
            model=config["model"],
            temperature=config["temperature"],
            max_output_tokens=config["max_output_tokens"],
            google_api_key=gemini_api_key,
            convert_system_message_to_human=True,
            timeout=300,
            max_retries=5,
        )
        | StrOutputParser()
    )

    logger.info("Pipeline RAG criado com sucesso")
    return RunnableWithMessageHistory(
        core_rag_chain,
        get_session_history,
        input_messages_key="pergunta",
        history_messages_key="memoria",
    )


async def get_session_history(session_id: str) -> list:
    """Função para obter histórico da sessão do banco de dados."""
    try:
        history = await database_memory_handler.get_conversation_history(
            session_id, limit=20
        )
        return history
    except Exception as e:
        logger.error(f"Erro ao obter histórico da sessão {session_id}: {e}")
        return []


def create_enhanced_memory_pipeline(
    use_web_search: bool = False, use_reflection: bool = False
):
    """Cria um pipeline RAG com memória otimizada baseada em PostgreSQL."""

    # Verificar se LangSmith está ativo
    if LANGSMITH_ENABLED:
        logger.info("�� LangSmith tracing está ativo para este pipeline")
    else:
        logger.warning("⚠️ LangSmith tracing não está ativo")

    config = config_manager.get_config("multi_vectorstore")

    retriever_map = {
        f"{s.name.lower()}_contexto": get_retriever_for_section(s) for s in Section
    }

    async def enhanced_pipeline_with_memory(inputs):
        """Pipeline com memória otimizada baseada em PostgreSQL."""
        session_id = inputs.get("session_id", "default")
        question = inputs.get("pergunta", "")

        await database_memory_handler.add_message(session_id, "user", question)

        memory = await database_memory_handler.build_memory_for_prompt(session_id)

        pipeline_inputs = {
            "pergunta": question,
            "memoria": memory,
            "session_id": session_id,
        }

        for key, retriever in retriever_map.items():
            pipeline_inputs[key] = safe_invoke(retriever, question)

        if use_web_search and use_reflection:
            combined = combine_contexts_with_web_search_and_reflection(
                pipeline_inputs, use_web_search=True, use_reflection=True
            )
        elif use_web_search:
            combined = combine_contexts_with_web_search(
                pipeline_inputs, use_web_search=True
            )
        elif use_reflection:
            combined = combine_contexts_with_reflection(
                pipeline_inputs, use_reflection=True
            )
        else:
            combined = combine_contexts(pipeline_inputs)

        return combined

    gemini_api_key = validate_env_variable("GEMINI_API_KEY")

    core_rag_chain = (
        enhanced_pipeline_with_memory
        | get_prompt_template(use_json=True)
        | ChatGoogleGenerativeAI(
            model=config["model"],
            temperature=config["temperature"],
            max_output_tokens=config["max_output_tokens"],
            google_api_key=gemini_api_key,
            convert_system_message_to_human=True,
            timeout=300,
            max_retries=5,
        )
        | StrOutputParser()
    )

    logger.info("Pipeline RAG com memória PostgreSQL criado com sucesso")
    return core_rag_chain
