from langchain_community.chat_message_histories import ChatMessageHistory

from ..logging_config import get_memory_logger

logger = get_memory_logger()


def filter_irrelevant_messages(history: ChatMessageHistory):
    """Filtra mensagens irrelevantes preservando contexto importante."""
    filtered_messages = []

    for message in history.messages:
        content = message.get("content", "").strip()
        role = message.get("role", "")

        # Preserva todas as mensagens do sistema (resumos, contexto)
        if role == "system":
            filtered_messages.append(message)
            continue

        # Filtra mensagens muito curtas (exceto se contiverem entidades importantes)
        if len(content) < 10:
            # Verifica se contém entidades importantes
            if _contains_important_entities(content):
                filtered_messages.append(message)
            else:
                continue

        # Filtra respostas muito genéricas
        if _is_generic_response(content):
            continue

        # Mantém mensagens com conteúdo substancial
        filtered_messages.append(message)

    history.messages = filtered_messages


def _contains_important_entities(content: str) -> bool:
    """Verifica se o conteúdo contém entidades importantes."""
    content_upper = content.upper()

    # Unidades importantes da MTI
    important_units = [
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

    # Diretorias importantes da MTI
    important_directorates = [
        "GADP",
        "DTIC",
        "DIRC",
        "DAFI",
        "DIREX",
        "DIRETORIA",
        "DEPARTAMENTO",
    ]

    # Palavras-chave importantes da MTI
    important_keywords = [
        "RISCO",
        "INICIATIVA",
        "OBJETIVO",
        "META",
        "INDICADOR",
        "PROJETO",
        "PROGRAMA",
        "ESTRATÉGIA",
        "PLANEJAMENTO",
        "GESTÃO",
        "PROCESSO",
        "SERVICENOW",
        "PORTAL",
        "SISTEMA",
        "PMP",
        "IMGG",
        "IESGO",
    ]

    # Verifica unidades
    for unit in important_units:
        if unit in content_upper:
            return True

    # Verifica diretorias
    for directorate in important_directorates:
        if directorate in content_upper:
            return True

    # Verifica palavras-chave
    for keyword in important_keywords:
        if keyword in content_upper:
            return True

    return False


def _is_generic_response(content: str) -> bool:
    """Verifica se é uma resposta muito genérica."""
    content_lower = content.lower()

    # Respostas genéricas que devem ser filtradas
    generic_responses = [
        "ok",
        "entendi",
        "certo",
        "sim",
        "não",
        "claro",
        "perfeito",
        "obrigado",
        "valeu",
        "blz",
        "beleza",
        "tá",
        "ta",
        "okay",
        "concordo",
        "discordo",
        "pode ser",
        "talvez",
        "depende",
    ]

    # Verifica se é apenas uma resposta genérica
    content_clean = content_lower.strip()
    if content_clean in generic_responses:
        return True

    # Verifica se contém apenas respostas genéricas
    words = content_clean.split()
    if len(words) <= 2:
        if all(word in generic_responses for word in words):
            return True

    return False


def filter_duplicate_messages(history: ChatMessageHistory):
    """Remove mensagens duplicadas consecutivas."""
    if not history.messages:
        return

    filtered_messages = []
    last_content = None

    for message in history.messages:
        content = message.get("content", "").strip()

        # Preserva mensagens do sistema
        if message.get("role") == "system":
            filtered_messages.append(message)
            continue

        # Verifica se é duplicata da anterior
        if content != last_content:
            filtered_messages.append(message)
            last_content = content
        else:
            pass

    history.messages = filtered_messages


def filter_noise_messages(history: ChatMessageHistory):
    """Remove mensagens com muito ruído ou formatação inadequada."""
    filtered_messages = []

    for message in history.messages:
        content = message.get("content", "")
        role = message.get("role", "")

        # Preserva mensagens do sistema
        if role == "system":
            filtered_messages.append(message)
            continue

        # Verifica se tem muito ruído
        if _has_too_much_noise(content):
            continue

        filtered_messages.append(message)

    history.messages = filtered_messages


def _has_too_much_noise(content: str) -> bool:
    """Verifica se o conteúdo tem muito ruído."""
    if not content:
        return True

    # Conta caracteres especiais
    special_chars = sum(1 for c in content if not c.isalnum() and not c.isspace())
    total_chars = len(content)

    # Se mais de 50% são caracteres especiais, é ruído
    if total_chars > 0 and (special_chars / total_chars) > 0.5:
        return True

    # Verifica se tem muitas quebras de linha consecutivas
    if "\n\n\n" in content:
        return True

    # Verifica se tem muitas repetições
    words = content.split()
    if len(words) > 10:
        unique_words = set(words)
        if len(unique_words) / len(words) < 0.3:  # Muitas repetições
            return True

    return False
