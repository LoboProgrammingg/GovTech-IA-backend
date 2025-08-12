from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, validator


class PipelineConfigBase(BaseModel):
    """Schema base para configuração do pipeline."""

    model: str = Field(..., description="Modelo de IA a ser usado")
    temperature: float = Field(
        ..., ge=0.0, le=2.0, description="Temperatura do modelo (0.0-2.0)"
    )
    max_output_tokens: int = Field(
        ..., ge=1, le=100000, description="Máximo de tokens de saída"
    )
    thinking_budget: int = Field(
        ..., ge=1, le=10000, description="Orçamento de pensamento"
    )

    @validator("temperature", pre=True)
    def convert_temperature(cls, v):
        """Converte temperatura do banco (inteiro) para float."""
        if isinstance(v, int):
            return v / 100.0
        return v


class PipelineConfigCreate(PipelineConfigBase):
    """Schema para criação de configuração do pipeline."""

    pipeline_type: str = Field(..., description="Tipo do pipeline")


class PipelineConfigUpdate(BaseModel):
    """Schema para atualização de configuração do pipeline."""

    model: Optional[str] = Field(None, description="Modelo de IA a ser usado")
    temperature: Optional[float] = Field(
        None, ge=0.0, le=2.0, description="Temperatura do modelo (0.0-2.0)"
    )
    max_output_tokens: Optional[int] = Field(
        None, ge=1, le=100000, description="Máximo de tokens de saída"
    )
    thinking_budget: Optional[int] = Field(
        None, ge=1, le=10000, description="Orçamento de pensamento"
    )
    is_active: Optional[bool] = Field(None, description="Se a configuração está ativa")

    @validator("temperature", pre=True)
    def convert_temperature(cls, v):
        """Converte temperatura do banco (inteiro) para float."""
        if isinstance(v, int):
            return v / 100.0
        return v


class PipelineConfigResponse(PipelineConfigBase):
    """Schema para resposta de configuração do pipeline."""

    id: int = Field(..., description="ID único da configuração")
    pipeline_type: str = Field(..., description="Tipo do pipeline")
    is_active: bool = Field(..., description="Se a configuração está ativa")
    created_at: datetime = Field(..., description="Data de criação")
    updated_at: Optional[datetime] = Field(None, description="Data de atualização")
    created_by: Optional[str] = Field(None, description="Usuário que criou")
    updated_by: Optional[str] = Field(None, description="Usuário que atualizou")

    class Config:
        from_attributes = True


class PipelineConfigListResponse(BaseModel):
    """Schema para resposta de lista de configurações."""

    status: str = Field(..., description="Status da operação")
    message: str = Field(..., description="Mensagem descritiva")
    data: list[PipelineConfigResponse] = Field(
        ..., description="Lista de configurações"
    )


class PipelineConfigSingleResponse(BaseModel):
    """Schema para resposta de configuração única."""

    status: str = Field(..., description="Status da operação")
    message: str = Field(..., description="Mensagem descritiva")
    data: PipelineConfigResponse = Field(..., description="Configuração do pipeline")


class PipelineConfigUpdateResponse(BaseModel):
    """Schema para resposta de atualização."""

    status: str = Field(..., description="Status da operação")
    message: str = Field(..., description="Mensagem descritiva")
    data: PipelineConfigResponse = Field(..., description="Configuração atualizada")
    updated_fields: list[str] = Field(..., description="Campos que foram atualizados")


class PipelineConfigSyncResponse(BaseModel):
    """Schema para resposta de sincronização."""

    status: str = Field(..., description="Status da operação")
    message: str = Field(..., description="Mensagem descritiva")
    data: dict = Field(..., description="Configurações sincronizadas")
