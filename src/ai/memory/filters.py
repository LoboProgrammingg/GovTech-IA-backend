from langchain_community.chat_message_histories import ChatMessageHistory

from ..logging_config import get_memory_logger

logger = get_memory_logger()


def filter_irrelevant_messages(history: ChatMessageHistory):
    """Filtra mensagens irrelevantes preservando contexto importante."""
    filtered_messages = []

    for message in history.messages:
        content = message.get("content", "").strip()
        role = message.get("role", "")

        
        if role == "system":
            filtered_messages.append(message)
            continue

        
        if len(content) < 10:
            
            if _contains_important_entities(content):
                filtered_messages.append(message)
            else:
                continue

        
        if _is_generic_response(content):
            continue

        
        filtered_messages.append(message)

    history.messages = filtered_messages


def _contains_important_entities(content: str) -> bool:
    """Verifica se o conteúdo contém entidades importantes."""
    content_upper = content.upper()

    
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

    
    important_directorates = [
        "GADP",
        "DTIC",
        "DIRC",
        "DAFI",
        "DIREX",
        "DIRETORIA",
        "DEPARTAMENTO",
    ]

    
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

    
    for unit in important_units:
        if unit in content_upper:
            return True

    
    for directorate in important_directorates:
        if directorate in content_upper:
            return True

    
    for keyword in important_keywords:
        if keyword in content_upper:
            return True

    return False


def _is_generic_response(content: str) -> bool:
    """Verifica se é uma resposta muito genérica."""
    content_lower = content.lower()

    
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

    
    content_clean = content_lower.strip()
    if content_clean in generic_responses:
        return True

    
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

        
        if message.get("role") == "system":
            filtered_messages.append(message)
            continue

        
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

        
        if role == "system":
            filtered_messages.append(message)
            continue

        
        if _has_too_much_noise(content):
            continue

        filtered_messages.append(message)

    history.messages = filtered_messages


def _has_too_much_noise(content: str) -> bool:
    """Verifica se o conteúdo tem muito ruído."""
    if not content:
        return True

    
    special_chars = sum(1 for c in content if not c.isalnum() and not c.isspace())
    total_chars = len(content)

    
    if total_chars > 0 and (special_chars / total_chars) > 0.5:
        return True

    
    if "\n\n\n" in content:
        return True

    
    words = content.split()
    if len(words) > 10:
        unique_words = set(words)
        if len(unique_words) / len(words) < 0.3:  
            return True

    return False
