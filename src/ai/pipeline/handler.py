from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_google_genai import ChatGoogleGenerativeAI
# Retornando handler.py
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
        | get_prompt_template()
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
    config = config_manager.get_config("multi_vectorstore")

    retriever_map = {
        f"{s.name.lower()}_contexto": get_retriever_for_section(s) for s in Section
    }

    async def enhanced_pipeline_with_memory(inputs):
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
        | get_prompt_template()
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


async def stream_chat_response(
    pergunta: str,
    session_id: str,
    use_web_search: bool = False,
    use_reflection: bool = False,
):

    logger.info(
        f"Iniciando stream para sessão {session_id} com web_search={use_web_search} e reflection={use_reflection}"
    )
    try:
        pipeline = create_enhanced_memory_pipeline(
            use_web_search=use_web_search, use_reflection=use_reflection
        )

        inputs = {"pergunta": pergunta, "session_id": session_id}

        async for chunk in pipeline.astream(inputs):
            yield chunk
        
        logger.info(f"Stream para sessão {session_id} concluído com sucesso.")

    except Exception as e:
        logger.error(f"Erro durante o streaming para a sessão {session_id}: {e}")
        yield "Ocorreu um erro ao processar sua solicitação. Por favor, tente novamente."
