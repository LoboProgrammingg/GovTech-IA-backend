from typing import List, Optional

from pydantic import BaseModel, Field


class RetrieverConfigUpdate(BaseModel):
    """Schema para atualização de configuração de retriever."""

    search_type: Optional[str] = Field(
        None, description="Tipo de busca (mmr, similarity, etc.)", example="mmr"
    )
    k: Optional[int] = Field(
        None, description="Número de documentos a retornar", ge=1, le=100, example=6
    )
    fetch_k: Optional[int] = Field(
        None,
        description="Número de documentos a buscar antes de filtrar",
        ge=1,
        le=200,
        example=22,
    )
    rerank_top_n: Optional[int] = Field(
        None, description="Número de documentos para reranking", ge=1, le=50, example=2
    )
    use_reranker: Optional[bool] = Field(
        None, description="Se deve usar reranker", example=True
    )


class RetrieverConfigResponse(BaseModel):
    """Schema para resposta de configuração de retriever."""
    # ✅ CORRETO: Este modelo já inclui todos os campos necessários que a sua API retorna.
    section: str = Field(..., description="Nome da seção")
    collection_name: str = Field(..., description="Nome da collection")
    function_name: str = Field(..., description="Nome da função do vectorstore")
    search_type: str = Field(..., description="Tipo de busca")
    k: int = Field(..., description="Número de documentos a retornar")
    fetch_k: int = Field(..., description="Número de documentos a buscar")
    rerank_top_n: int = Field(..., description="Número de documentos para reranking")
    use_reranker: bool = Field(..., description="Se usa reranker")


class RetrieverConfigUpdateResponse(BaseModel):
    """Schema para resposta de atualização de configuração."""
    # ✅ CORRETO: Também inclui todos os campos para uma resposta consistente.
    section: str = Field(..., description="Nome da seção")
    collection_name: str = Field(..., description="Nome da collection")
    function_name: str = Field(..., description="Nome da função do vectorstore")
    search_type: str = Field(..., description="Tipo de busca")
    k: int = Field(..., description="Número de documentos a retornar")
    fetch_k: int = Field(..., description="Número de documentos a buscar")
    rerank_top_n: int = Field(..., description="Número de documentos para reranking")
    use_reranker: bool = Field(..., description="Se usa reranker")
    updated_fields: list[str] = Field(..., description="Campos que foram atualizados")


class SectionInfo(BaseModel):
    """Schema para informação de seção."""

    name: str = Field(..., description="Nome da seção")
    display_name: str = Field(..., description="Nome de exibição da seção")
    has_config: bool = Field(..., description="Se tem configuração definida")


class ConfigsListResponse(BaseModel):
    """Schema para resposta de lista de configurações."""
    # ✅ CORRETO: Define a estrutura de envelope para a lista de configs.
    status: str = Field(..., description="Status da operação")
    message: str = Field(..., description="Mensagem descritiva")
    data: list[RetrieverConfigResponse] = Field(
        ..., description="Lista de configurações"
    )


class ConfigResponse(BaseModel):
    """Schema para resposta de configuração única."""

    status: str = Field(..., description="Status da operação")
    message: str = Field(..., description="Mensagem descritiva")
    data: RetrieverConfigResponse = Field(..., description="Configuração do retriever")


class ConfigUpdateResponse(BaseModel):
    """Schema para resposta de atualização."""

    status: str = Field(..., description="Status da operação")
    message: str = Field(..., description="Mensagem descritiva")
    data: RetrieverConfigUpdateResponse = Field(
        ..., description="Configuração atualizada"
    )


class SectionsListResponse(BaseModel):
    """Schema para resposta de lista de seções."""

    status: str = Field(..., description="Status da operação")
    message: str = Field(..., description="Mensagem descritiva")
    data: list[SectionInfo] = Field(..., description="Lista de seções")