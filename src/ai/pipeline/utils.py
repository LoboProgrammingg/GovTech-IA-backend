import os
from typing import Any, Dict, List, Optional

from langchain.schema import Document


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
