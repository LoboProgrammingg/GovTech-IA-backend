import os

from ..logging_config import get_pipeline_logger
from ..tools.reflection import enhance_response_with_reflection, should_use_reflection

# Importamos as duas funções necessárias do web_search
from ..tools.web_search import enhance_context_with_web_search, should_use_web_search

logger = get_pipeline_logger()


def validate_env_variable(env_var_name):
    value = os.getenv(env_var_name)
    if not value:
        raise ValueError(f"Variável de ambiente '{env_var_name}' não está definida.")
    return value


def safe_invoke(retriever, question):
    if retriever is None:
        logger.warning(f"❌ Retriever é None para pergunta: {question}")
        return []
    try:
        logger.debug(f"🔍 Invocando retriever para pergunta: {question[:100]}...")
        result = retriever.invoke(question)
        if isinstance(result, list):
            logger.debug(f"✅ Retriever retornou {len(result)} documentos.")
        return result
    except Exception as e:
        logger.error(f"❌ Erro ao invocar retriever: {e}", exc_info=True)
        return []


def combine_contexts(inputs):
    """Combina apenas os contextos internos dos retrievers."""
    logger.debug("Iniciando combinação de contextos internos")

    context_keys = [key for key in inputs if key.endswith("_contexto")]
    combined_contexts_list = []

    for key in sorted(context_keys):
        context_data = inputs.get(key)
        if context_data and isinstance(context_data, list) and context_data:
            context_text = "\n".join([doc.page_content for doc in context_data])
            source_name = key.replace("_contexto", "").upper()
            combined_contexts_list.append(
                f"--- Documentos de {source_name} ---\n{context_text}"
            )

    final_combined_context = "\n\n".join(filter(None, combined_contexts_list))

    logger.info(
        f"Combinação de contextos internos concluída: {len(final_combined_context)} caracteres."
    )

    return {
        "pergunta": inputs["pergunta"],
        "contexto": final_combined_context,
        "memoria": inputs["memoria"],
    }


def combine_contexts_with_web_search(inputs, use_web_search: bool = False):
    """Combina contextos internos e, se o usuário pedir OU a pergunta contiver palavras-chave, enriquece com busca na web."""
    base_result = combine_contexts(inputs)
    question = inputs["pergunta"]

    # --- LÓGICA HÍBRIDA APLICADA AQUI ---
    # A busca acontece se a flag 'use_web_search' for True OU se a função 'should_use_web_search' retornar True.
    if use_web_search or should_use_web_search(question):
        log_msg = (
            "Ativando busca na web por flag do usuário."
            if use_web_search
            else "Ativando busca na web por palavra-chave."
        )
        logger.info(f"{log_msg} Pergunta: {question[:100]}...")

        enhanced_context = enhance_context_with_web_search(
            original_context=base_result["contexto"],
            original_question=question,
        )
        base_result["contexto"] = enhanced_context
        logger.info("Contexto enriquecido com busca web.")

    return base_result


def combine_contexts_with_reflection(inputs, use_reflection: bool = False):
    """Combina contextos e opcionalmente aplica reflexão (se o usuário pedir OU a pergunta contiver palavras-chave)."""
    base_result = combine_contexts(inputs)
    question = inputs["pergunta"]

    if use_reflection or should_use_reflection(question):
        log_msg = (
            "Ativando reflexão por flag do usuário."
            if use_reflection
            else "Ativando reflexão por palavra-chave."
        )
        logger.info(f"{log_msg} Pergunta: {question[:100]}...")

        enhanced_context = enhance_response_with_reflection(
            original_question=question,
            original_response=base_result["contexto"],
            context=base_result["contexto"],
        )
        base_result["contexto"] = enhanced_context
        logger.info("Reflexão aplicada. Contexto enriquecido.")

    return base_result


def combine_contexts_with_web_search_and_reflection(
    inputs, use_web_search: bool = False, use_reflection: bool = False
):
    """Combina contextos e aplica ferramentas seguindo a lógica híbrida."""
    result_with_web_search = combine_contexts_with_web_search(inputs, use_web_search)

    # Depois, sobre o resultado (que pode ou não ter sido enriquecido pela web), decide sobre a reflexão
    final_result = combine_contexts_with_reflection(
        result_with_web_search, use_reflection
    )

    return final_result
