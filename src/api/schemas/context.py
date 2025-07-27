from typing import Any, Dict

from pydantic import BaseModel, Field


class ContextCreate(BaseModel):
    nome: str = Field(..., description="Nome do contexto")
    descricao: str = Field(..., description="Descrição do contexto")
    dados: Dict[str, Any] = Field(..., description="Dados do contexto (livre)")
