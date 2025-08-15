from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_google_genai import ChatGoogleGenerativeAI

from ..logging_config import get_pipeline_logger
from ..memory.memory_handler import get_session_history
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

    import os

    langsmith_tracing = os.getenv("LANGSMITH_TRACING")
    langsmith_project = os.getenv("LANGSMITH_PROJECT")
    langsmith_api_key = os.getenv("LANGSMITH_API_KEY")

    if langsmith_tracing == "true" and langsmith_api_key:
        logger.info("LangSmith tracing ativado")
        logger.debug(f"LANGSMITH_PROJECT: {langsmith_project}")
        logger.debug(f"LANGSMITH_API_KEY: {langsmith_api_key[:10]}...")

        os.environ["LANGCHAIN_TRACING_V2"] = "true"
        os.environ["LANGCHAIN_ENDPOINT"] = os.getenv(
            "LANGSMITH_ENDPOINT", "https://api.smith.langchain.com"
        )
        os.environ["LANGCHAIN_API_KEY"] = langsmith_api_key
        os.environ["LANGCHAIN_PROJECT"] = langsmith_project
    else:
        logger.warning("LangSmith tracing não está ativo")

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
            request_timeout=300,
            max_retries=5,
            retry_delay=3,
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
