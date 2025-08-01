import os

from ..tools.reflection import enhance_response_with_reflection, should_use_reflection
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
    print(
        f"🔍 DEBUG: combine_contexts_with_web_search chamado com use_web_search={use_web_search}"
    )

    base_result = combine_contexts(inputs)

    if use_web_search:
        print(f"🌐 DEBUG: Iniciando busca na web para pergunta: {inputs['pergunta']}")
        enhanced_context = enhance_context_with_web_search(
            original_context=base_result["contexto"],
            question=inputs["pergunta"],
            use_web_search=use_web_search,
            web_results_count=3,
        )
        base_result["contexto"] = enhanced_context
        print(f"✅ DEBUG: Web search concluído. Contexto enriquecido.")
    else:
        print(f"⚠️ DEBUG: Web search não ativado para esta pergunta.")

    return base_result


def combine_contexts_with_reflection(inputs, use_reflection: bool = False):
    """
    Combina contextos e opcionalmente aplica reflexão.
    """
    print(
        f"🤔 DEBUG: combine_contexts_with_reflection chamado com use_reflection={use_reflection}"
    )

    base_result = combine_contexts(inputs)

    if use_reflection:
        print(f"🤔 DEBUG: Iniciando reflexão para pergunta: {inputs['pergunta']}")

        if use_reflection:
            print(f"🤔 DEBUG: Reflexão FORÇADA pelo usuário (use_reflection=True)")
            should_reflect = True
        else:
            should_reflect = should_use_reflection(inputs["pergunta"])
            print(f"🤔 DEBUG: should_use_reflection retorna: {should_reflect}")

        if should_reflect:
            enhanced_context = enhance_response_with_reflection(
                original_question=inputs["pergunta"],
                original_response=base_result["contexto"],
                context=base_result["contexto"],
                thinking_steps=3,
                force_reflection=use_reflection,
            )
            base_result["contexto"] = enhanced_context
            print(f"✅ DEBUG: Reflexão aplicada. Contexto enriquecido.")
        else:
            print(f"⚠️ DEBUG: Reflexão não aplicada - pergunta não requer reflexão.")
    else:
        print(f"⚠️ DEBUG: Reflexão não ativada para esta pergunta.")

    return base_result


def combine_contexts_with_web_search_and_reflection(
    inputs, use_web_search: bool = False, use_reflection: bool = False
):
    """
    Combina contextos, opcionalmente enriquece com busca na web e aplica reflexão.
    """
    print(
        f"🔄 DEBUG: combine_contexts_with_web_search_and_reflection chamado"
        f" | use_web_search={use_web_search} | use_reflection={use_reflection}"
    )

    if use_web_search:
        print(f"🌐 DEBUG: Aplicando web search primeiro...")
        result = combine_contexts_with_web_search(inputs, use_web_search=True)
    else:
        result = combine_contexts(inputs)

    if use_reflection:
        print(f"🤔 DEBUG: Aplicando reflexão...")

        reflection_inputs = {
            "pergunta": inputs["pergunta"],
            "contexto": result["contexto"],
            "memoria": inputs["memoria"],
        }

        result = combine_contexts_with_reflection(
            reflection_inputs, use_reflection=True
        )

    return result
