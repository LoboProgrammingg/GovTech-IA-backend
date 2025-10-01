from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel
from langchain_core.runnables.history import RunnableWithMessageHistory
# O import de genai_types não é mais estritamente necessário para a declaração, mas é bom manter
from google.genai import types as genai_types
from langchain_google_genai import ChatGoogleGenerativeAI

from ..logging_config import get_pipeline_logger
from ..memory.database_memory import database_memory_handler
from ..prompt.prompt_template import get_prompt_template
from ..retriever.retrievers import get_retriever_for_section
from ..retriever.section import Section
from . import config_manager
from .utils import (
    combine_contexts,
    combine_contexts_with_reflection,
    safe_invoke,
    validate_env_variable,
)

logger = get_pipeline_logger()


# APLICANDO A CORREÇÃO NA PRIMEIRA FUNÇÃO
def create_pipeline_with_separated_vectorstores(
    use_web_search: bool = False, use_reflection: bool = False
):
    config = config_manager.get_config("multi_vectorstore")
    retriever_map = { f"{s.name.lower()}_contexto": get_retriever_for_section(s) for s in Section }
    content_preparation_steps = { "pergunta": lambda x: x["pergunta"], "memoria": lambda x: x["memoria"], }
    for key, retriever in retriever_map.items():
        content_preparation_steps[key] = lambda x, r=retriever: safe_invoke(r, x["pergunta"])
    content_preparation = RunnableParallel(content_preparation_steps)

    if use_reflection:
        combine_contexts_step = content_preparation | (lambda x: combine_contexts_with_reflection(x, use_reflection=True))
    else:
        combine_contexts_step = content_preparation | combine_contexts

    gemini_api_key = validate_env_variable("GEMINI_API_KEY")
    
    # --- CORREÇÃO DEFINITIVA APLICADA ---
    model = ChatGoogleGenerativeAI(
        model=config["model"], temperature=config["temperature"], max_output_tokens=config["max_output_tokens"],
        google_api_key=gemini_api_key, convert_system_message_to_human=True, timeout=300, max_retries=5,
    )
    
    final_model_step = model
    if use_web_search:
        logger.info("🔎 Habilitando ferramentas nativas do Gemini (sintaxe de compatibilidade).")
        # Usa a sintaxe de dicionário, compatível com versões mais antigas
        llm_tools = [{"google_search": {}}, {"url_context": {}}]
        # Usa .bind_tools(), que é a forma correta do LangChain
        final_model_step = model.bind_tools(llm_tools)
        
    core_rag_chain = (
        combine_contexts_step
        | get_prompt_template(use_json=True)
        | final_model_step  # Usa a etapa correta do modelo aqui
        | StrOutputParser()
    )
    # --- FIM DA CORREÇÃO ---

    logger.info("Pipeline RAG (com busca nativa opcional) criado com sucesso")
    return RunnableWithMessageHistory(core_rag_chain, get_session_history, input_messages_key="pergunta", history_messages_key="memoria")


async def get_session_history(session_id: str) -> list:
    try:
        history = await database_memory_handler.get_conversation_history(session_id, limit=20)
        return history
    except Exception as e:
        logger.error(f"Erro ao obter histórico da sessão {session_id}: {e}")
        return []


# APLICANDO A CORREÇÃO NA FUNÇÃO PRINCIPAL
def create_enhanced_memory_pipeline(
    use_web_search: bool = False, use_reflection: bool = False
):
    config = config_manager.get_config("multi_vectorstore")
    retriever_map = {f"{s.name.lower()}_contexto": get_retriever_for_section(s) for s in Section}

    async def enhanced_pipeline_with_memory(inputs):
        session_id, question = inputs.get("session_id", "default"), inputs.get("pergunta", "")
        await database_memory_handler.add_message(session_id, "user", question)
        memory = await database_memory_handler.build_memory_for_prompt(session_id)
        pipeline_inputs = {"pergunta": question, "memoria": memory, "session_id": session_id}
        for key, retriever in retriever_map.items():
            pipeline_inputs[key] = safe_invoke(retriever, question)
        if use_reflection:
            return combine_contexts_with_reflection(pipeline_inputs, use_reflection=True)
        return combine_contexts(pipeline_inputs)

    gemini_api_key = validate_env_variable("GEMINI_API_KEY")
    
    # --- CORREÇÃO DEFINITIVA APLICADA ---
    
    # 1. Crie o modelo base sem ferramentas
    model = ChatGoogleGenerativeAI(
        model=config["model"], temperature=config["temperature"], max_output_tokens=config["max_output_tokens"],
        google_api_key=gemini_api_key, convert_system_message_to_human=True, timeout=300, max_retries=5,
    )

    # 2. Defina a etapa final do modelo, que pode ser o modelo base ou o modelo com ferramentas
    final_model_step = model
    if use_web_search:
        logger.info("🔎 Habilitando ferramentas nativas do Gemini (sintaxe de compatibilidade).")
        
        # 3. Use a sintaxe de dicionário, compatível com versões mais antigas
        llm_tools = [
            {"google_search": {}},
            {"url_context": {}},
        ]
        
        # 4. Use .bind_tools(), que é a forma correta do LangChain
        final_model_step = model.bind_tools(llm_tools)

    core_rag_chain = (
        enhanced_pipeline_with_memory
        | get_prompt_template(use_json=True)
        | final_model_step  # Use a etapa correta do modelo aqui
        | StrOutputParser()
    )
    # --- FIM DA CORREÇÃO ---

    logger.info("Pipeline RAG com memória PostgreSQL e busca nativa criado com sucesso")
    return core_rag_chain