import os

from ..logging_config import get_pipeline_logger
from ..tools.reflection import enhance_response_with_reflection, should_use_reflection
from ..tools.web_search import enhance_context_with_web_search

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
        logger.debug(f"🔍 Tipo do retriever: {type(retriever)}")

        result = retriever.invoke(question)

        if isinstance(result, list):
            logger.debug(f"✅ Retriever retornou {len(result)} documentos")
            if len(result) > 0:
                logger.debug(
                    f"✅ Primeiro documento: {result[0].page_content[:100]}..."
                )
            else:
                # Não gera warning para retriever vazio - isso é esperado para collections vazias
                logger.debug(
                    "ℹ️ Retriever retornou lista vazia (collection pode estar vazia)"
                )
        else:
            logger.debug(f"✅ Retriever retornou: {type(result)}")

        return result
    except Exception as e:
        logger.error(f"❌ Erro ao invocar retriever: {e}")
        return []


def combine_contexts(inputs):
    logger.debug("Iniciando combinação de contextos")
    logger.debug(f"🔍 Inputs recebidos: {list(inputs.keys())}")

    context_keys = [
        "iniciativas_contexto",
        "iesgo_contexto",
        "imgg_contexto",
        "indicadores_contexto",
        "diagnostico_imgg_contexto",
        "diagnostico_iesgo_contexto",
        "oms_contexto",
        "padroes_contexto",
        "pta_contexto",
        "riscos_contexto",
        "estatuto_social_contexto",
        "estrutura_processos_contexto",
        "regimento_interno_contexto",
        "gerentes_contexto",
    ]

    combined_contexts_list = []
    contexts_found = 0

    for key in context_keys:
        context_data = inputs.get(key)
        logger.debug(
            f"🔍 Verificando '{key}': {type(context_data)} - {context_data is not None}"
        )

        if context_data:
            contexts_found += 1
            if isinstance(context_data, list):
                context_text = "\n".join([doc.page_content for doc in context_data])
                logger.debug(f"✅ Contexto '{key}': {len(context_data)} documentos")
            else:
                context_text = str(context_data)
                logger.debug(f"✅ Contexto '{key}': texto direto")
            combined_contexts_list.append(context_text)
        else:
            logger.debug(f"❌ Contexto '{key}': NÃO encontrado")

    final_combined_context = "\n\n".join(filter(None, combined_contexts_list))

    logger.info(
        f"Combinação concluída: {contexts_found} contextos encontrados, {len(final_combined_context)} caracteres"
    )

    return {
        "pergunta": inputs["pergunta"],
        "contexto": final_combined_context,
        "memoria": inputs["memoria"],
    }


def combine_contexts_with_web_search(inputs, use_web_search: bool = False):
    """
    Combina contextos e opcionalmente enriquece com busca na web.
    """
    logger.debug(
        f"combine_contexts_with_web_search chamado com use_web_search={use_web_search}"
    )

    base_result = combine_contexts(inputs)

    if use_web_search:
        logger.info(
            f"Iniciando busca na web para pergunta: {inputs['pergunta'][:100]}..."
        )
        enhanced_context = enhance_context_with_web_search(
            original_context=base_result["contexto"],
            original_question=inputs["pergunta"],
            web_results_count=4,
        )
        base_result["contexto"] = enhanced_context
        logger.info("Web search concluído. Contexto enriquecido.")
    else:
        logger.debug("Web search não ativado para esta pergunta.")

    return base_result


def combine_contexts_with_reflection(inputs, use_reflection: bool = False):
    """
    Combina contextos e opcionalmente aplica reflexão.
    """
    logger.debug(
        f"combine_contexts_with_reflection chamado com use_reflection={use_reflection}"
    )

    base_result = combine_contexts(inputs)

    if use_reflection:
        logger.info(f"Iniciando reflexão para pergunta: {inputs['pergunta'][:100]}...")

        if use_reflection:
            logger.debug("Reflexão FORÇADA pelo usuário (use_reflection=True)")
            should_reflect = True
        else:
            should_reflect = should_use_reflection(inputs["pergunta"])
            logger.debug(f"should_use_reflection retorna: {should_reflect}")

        if should_reflect:
            enhanced_context = enhance_response_with_reflection(
                original_question=inputs["pergunta"],
                original_response=base_result["contexto"],
                context=base_result["contexto"],
                thinking_steps=3,
                force_reflection=use_reflection,
            )
            base_result["contexto"] = enhanced_context
            logger.info("Reflexão aplicada. Contexto enriquecido.")
        else:
            logger.debug("Reflexão não aplicada - pergunta não requer reflexão.")
    else:
        logger.debug("Reflexão não ativada para esta pergunta.")

    return base_result


def combine_contexts_with_web_search_and_reflection(
    inputs, use_web_search: bool = False, use_reflection: bool = False
):
    """
    Combina contextos, opcionalmente enriquece com busca na web e aplica reflexão.
    """
    logger.debug(
        f"combine_contexts_with_web_search_and_reflection chamado | use_web_search={use_web_search} | use_reflection={use_reflection}"
    )

    base_result = combine_contexts(inputs)
    logger.info(f"✅ Contexto base criado: {len(base_result['contexto'])} caracteres")

    if use_web_search:
        logger.info("Aplicando web search...")
        enhanced_context = enhance_context_with_web_search(
            original_context=base_result["contexto"],
            original_question=inputs["pergunta"],
            web_results_count=4,
        )
        base_result["contexto"] = enhanced_context
        logger.info(f"✅ Contexto com web search: {len(enhanced_context)} caracteres")

    if use_reflection:
        logger.info("Aplicando reflexão...")
        enhanced_context = enhance_response_with_reflection(
            original_question=inputs["pergunta"],
            original_response=base_result["contexto"],
            context=base_result["contexto"],
            thinking_steps=5,
            force_reflection=True,
        )
        base_result["contexto"] = enhanced_context
        logger.info(f"✅ Contexto com reflexão: {len(enhanced_context)} caracteres")

    logger.info(f"🎯 Contexto final: {len(base_result['contexto'])} caracteres")
    return base_result
