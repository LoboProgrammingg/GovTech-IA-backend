from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_google_genai import ChatGoogleGenerativeAI

CHAT_SUMMARIZATION_PROMPT = """
---INSTRUÇÕES PARA SUMARIZADOR DE CONVERSA COM PRESERVAÇÃO DE CONTEXTO - MTI---

Você é um assistente especializado em sumarizar conversas sobre Planejamento e Gestão Estratégica da MTI (Empresa Mato-grossense de Tecnologia da Informação).
Seu objetivo é criar um resumo **analítico, estruturado e que preserve TODAS as entidades e referências importantes** para manter a continuidade da conversa.

**REGRAS CRÍTICAS:**

1. **PRESERVAÇÃO DE ENTIDADES DA MTI:**
   - SEMPRE mantenha os nomes específicos de unidades (UGGOV, UGPRO, OUVIDORIA, UNIJUR, ASSCOM, UNICRS, UNISECI, DTIC, UGSTI, UGITI, UGSDG, UGGDC, UGGDI, UGARQ, DIRC, UGVEN, UGEPV, UGENP, UGOFF, UGADM, UGPES, UGACO)
   - SEMPRE mantenha nomes de diretorias (GADP, DTIC, DIRC, DAFI, DIREX)
   - SEMPRE mantenha nomes de iniciativas (IMGG_, iESGo_, Risco Estratégico_)
   - SEMPRE mantenha nomes de riscos, indicadores, metas, processos
   - NUNCA substitua nomes específicos por pronomes genéricos

2. **PRESERVAÇÃO DE REFERÊNCIAS:**
   - Mantenha o contexto de "essa unidade", "os riscos", "essa iniciativa"
   - Especifique sempre a que entidade se refere
   - Exemplo: "essa unidade (UGGOV)" em vez de apenas "essa unidade"

3. **ESTRUTURA DO RESUMO:**
   - Tópico principal da conversa
   - Unidades e diretorias mencionadas (com nomes completos)
   - Iniciativas, projetos e programas discutidos
   - Riscos e indicadores mencionados
   - Perguntas e respostas principais
   - Contexto de referências anafóricas
   - Pendências ou tópicos para continuidade

4. **CONTINUIDADE:**
   - O resumo deve permitir que a conversa continue sem perda de contexto
   - Mantenha todas as informações necessárias para referências futuras
   - Preserve o estado atual da discussão sobre a MTI

---
Histórico de Mensagens para Sumarizar:
{history}

---
Contexto Atual (se disponível):
{current_context}

---
Resumo Estruturado com Preservação de Contexto:
"""


def summarize_history(history: ChatMessageHistory, current_context: str = None) -> str:
    """Sumariza o histórico preservando contexto e entidades."""
    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash-preview-04-17",
            temperature=0,
            max_tokens=1000,  # Aumentado para mais detalhes
        )

        # Formata o histórico de forma estruturada
        formatted_history = []
        for i, msg in enumerate(history.messages):
            role = msg.get("role", "user").capitalize()
            content = msg.get("content", "")

            # Adiciona informações de contexto se disponíveis
            context_info = ""
            if "entities" in msg:
                entities = msg["entities"]
                if entities:
                    entity_names = [e["name"] for e in entities]
                    context_info = f" [Entidades: {', '.join(entity_names)}]"

            formatted_history.append(f"{i+1}. {role}: {content}{context_info}")

        full_history = "\n".join(formatted_history)

        # Prepara o contexto atual
        context_text = (
            current_context
            if current_context
            else "Nenhum contexto específico disponível"
        )

        # Gera o resumo
        prompt = CHAT_SUMMARIZATION_PROMPT.format(
            history=full_history, current_context=context_text
        )

        response = llm.invoke(prompt)
        summary = response.content

        return summary

    except Exception as e:
        # Fallback: resumo simples se houver erro
        logger.error(f"Erro na sumarização: {e}")
        return _create_simple_summary(history)


def _create_simple_summary(history: ChatMessageHistory) -> str:
    """Cria um resumo simples como fallback."""
    messages = [msg for msg in history.messages if msg.get("role") != "system"]

    if not messages:
        return "Conversa iniciada."

    # Extrai entidades mencionadas
    entities = set()
    for msg in messages:
        content = msg.get("content", "").upper()
        # Busca por unidades conhecidas da MTI
        known_units = [
            "UGGOV",
            "UGPRO",
            "OUVIDORIA",
            "UNIJUR",
            "ASSCOM",
            "UNICRS",
            "UNISECI",
            "DTIC",
            "UGSTI",
            "UGITI",
            "UGSDG",
            "UGGDC",
            "UGGDI",
            "UGARQ",
            "DIRC",
            "UGVEN",
            "UGEPV",
            "UGENP",
            "UGOFF",
            "UGADM",
            "UGPES",
            "UGACO",
        ]
        for unit in known_units:
            if unit in content:
                entities.add(unit)

        # Busca por diretorias
        known_directorates = ["GADP", "DTIC", "DIRC", "DAFI", "DIREX"]
        for directorate in known_directorates:
            if directorate in content:
                entities.add(directorate)

    # Conta mensagens
    user_messages = [msg for msg in messages if msg.get("role") == "user"]
    ai_messages = [msg for msg in messages if msg.get("role") == "assistant"]

    summary_parts = [
        f"Conversa sobre MTI com {len(user_messages)} perguntas e {len(ai_messages)} respostas."
    ]

    if entities:
        summary_parts.append(f"Entidades mencionadas: {', '.join(sorted(entities))}.")

    if user_messages:
        last_question = user_messages[-1].get("content", "")[:100]
        summary_parts.append(f"Última pergunta: {last_question}...")

    return " ".join(summary_parts)
