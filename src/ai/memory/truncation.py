import tiktoken
from langchain_community.chat_message_histories import ChatMessageHistory


def truncate_history_by_tokens(history: ChatMessageHistory, max_tokens: int):
    try:
        # Tenta usar gpt-4, se não funcionar usa cl100k_base
        encoder = tiktoken.encoding_for_model("gpt-4")
    except KeyError:
        # Fallback para encoding padrão
        encoder = tiktoken.get_encoding("cl100k_base")
    
    total_tokens = 0
    truncated_messages = []
    for message in reversed(history.messages):
        message_tokens = len(encoder.encode(message["content"]))
        if total_tokens + message_tokens > max_tokens:
            break
        truncated_messages.append(message)
        total_tokens += message_tokens
    history.messages = list(reversed(truncated_messages))
