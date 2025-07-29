import os
from typing import Any, Dict, List, Optional

from langchain.schema import Document

from ..tools.web_search import enhance_context_with_web_search


def validate_env_variable(env_var_name):
    value = os.getenv(env_var_name)
    if not value:
        raise ValueError(f"Variável de ambiente '{env_var_name}' não está definida.")
    return value


def safe_invoke(retriever, question):
    if retriever is None:
        return []
    try:
        return retriever.invoke(question)
    except Exception as e:
        print(f"Erro ao invocar retriever: {e}")
        return []


def combine_contexts(inputs):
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
    for key in context_keys:
        context_data = inputs.get(key)
        if context_data:
            if isinstance(context_data, list):
                context_text = "\n".join([doc.page_content for doc in context_data])
            else:
                context_text = str(context_data)
            combined_contexts_list.append(context_text)

    final_combined_context = "\n\n".join(filter(None, combined_contexts_list))

    return {
        "pergunta": inputs["pergunta"],
        "contexto": final_combined_context,
        "memoria": inputs["memoria"],
    }


def combine_contexts_with_web_search(inputs, use_web_search: bool = False):
    """
    Combina contextos e opcionalmente enriquece com busca na web.
    """
    base_result = combine_contexts(inputs)

    if use_web_search:
        enhanced_context = enhance_context_with_web_search(
            original_context=base_result["contexto"],
            question=inputs["pergunta"],
            use_web_search=use_web_search,
            web_results_count=3,
        )
        base_result["contexto"] = enhanced_context

    return base_result
