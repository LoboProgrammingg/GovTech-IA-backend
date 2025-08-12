import json
from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field, validator


class PromptConfigBase(BaseModel):
    """Schema base para configurações de prompt."""

    prompt_type: str = Field(..., description="Tipo do prompt (ex: mti_json, mti_xml)")
    name: str = Field(..., description="Nome do prompt")
    description: Optional[str] = Field(None, description="Descrição do prompt")
    content: str = Field(..., description="Conteúdo do prompt")
    version: str = Field(default="1.0.0", description="Versão do prompt")
    is_active: bool = Field(default=True, description="Se o prompt está ativo")
    is_default: bool = Field(default=False, description="Se é o prompt padrão")
    metadata_json: Optional[Dict[str, Any]] = Field(
        None, description="Metadados do prompt"
    )


class PromptConfigCreate(PromptConfigBase):
    """Schema para criação de prompt."""


class PromptConfigUpdate(BaseModel):
    """Schema para atualização de prompt."""

    name: Optional[str] = Field(None, description="Nome do prompt")
    description: Optional[str] = Field(None, description="Descrição do prompt")
    content: Optional[str] = Field(None, description="Conteúdo do prompt")
    version: Optional[str] = Field(None, description="Versão do prompt")
    is_active: Optional[bool] = Field(None, description="Se o prompt está ativo")
    is_default: Optional[bool] = Field(None, description="Se é o prompt padrão")
    metadata_json: Optional[Dict[str, Any]] = Field(
        None, description="Metadados do prompt"
    )


class PromptConfigResponse(PromptConfigBase):
    """Schema para resposta de prompt."""

    id: int = Field(..., description="ID único do prompt")
    created_at: datetime = Field(..., description="Data de criação")
    updated_at: Optional[datetime] = Field(None, description="Data de atualização")
    created_by: Optional[str] = Field(None, description="Usuário que criou")
    updated_by: Optional[str] = Field(None, description="Usuário que atualizou")

    @validator("metadata_json", pre=True)
    def parse_metadata_json(cls, v):
        """Converte string JSON para dict se necessário."""
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return None
        return v

    class Config:
        from_attributes = True


class PromptConfigListResponse(BaseModel):
    """Schema para lista de prompts."""

    prompts: list[PromptConfigResponse] = Field(..., description="Lista de prompts")
    total: int = Field(..., description="Total de prompts")
    page: int = Field(..., description="Página atual")
    size: int = Field(..., description="Tamanho da página")


class PromptConfigSyncResponse(BaseModel):
    """Schema para resposta de sincronização."""

    status: str = Field(..., description="Status da operação")
    message: str = Field(..., description="Mensagem da operação")
    data: Optional[Dict[str, Any]] = Field(None, description="Dados da operação")


class PromptConfigActivateRequest(BaseModel):
    """Schema para ativação de prompt."""

    prompt_type: str = Field(..., description="Tipo do prompt a ativar")


class PromptConfigTestRequest(BaseModel):
    """Schema para teste de prompt."""

    prompt_type: str = Field(..., description="Tipo do prompt a testar")
    test_context: str = Field(..., description="Contexto de teste")
    test_question: str = Field(..., description="Pergunta de teste")


class PromptConfigTestResponse(BaseModel):
    """Schema para resposta de teste de prompt."""

    success: bool = Field(..., description="Se o teste foi bem-sucedido")
    message: str = Field(..., description="Mensagem do teste")
    prompt_size: int = Field(..., description="Tamanho do prompt em caracteres")
    estimated_tokens: int = Field(..., description="Tokens estimados")
    test_result: Optional[str] = Field(None, description="Resultado do teste")
