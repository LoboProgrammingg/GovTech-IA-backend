from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    pergunta: str = Field(..., description="A pergunta do usuário para o chatbot.")
    session_id: str = Field(
        ..., description="O ID da sessão para manter o histórico da conversa."
    )
    use_web_search: bool = Field(
        default=False,
        description="Habilita busca na web para enriquecer a resposta com informações atualizadas.",
    )


class ChatResponse(BaseModel):
    resposta: str
    session_id: str
    web_search_used: bool = Field(
        default=False, description="Indica se a busca na web foi utilizada na resposta."
    )
