from typing import List, Optional

from pydantic import BaseModel, Field


class Prompt(BaseModel):
    name: str = Field(..., description="Nome único do prompt")
    content: str = Field(..., description="Conteúdo do prompt")
    description: Optional[str] = Field(None, description="Descrição opcional do prompt")
    tags: Optional[List[str]] = Field(
        None, description="Tags para organização do prompt"
    )
