from typing import Any, Optional

from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from .logging_config import get_responses_logger

logger = get_responses_logger()


class ApiResponse(BaseModel):
    success: bool = Field(
        True, description="Indica se a requisição foi bem-sucedida.", example=True
    )
    message: Optional[str] = Field(
        None,
        description="Mensagem de sucesso ou informação adicional.",
        example="Operação realizada com sucesso.",
    )
    data: Optional[Any] = Field(
        None,
        description="Dados retornados pela API.",
        example={"id": 1, "nome": "Exemplo"},
    )

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Operação realizada com sucesso.",
                "data": {"id": 1, "nome": "Exemplo"},
            }
        }


class ApiError(BaseModel):
    success: bool = Field(
        False, description="Indica que houve erro na requisição.", example=False
    )
    message: str = Field(
        ..., description="Mensagem de erro.", example="Recurso não encontrado."
    )
    error_code: Optional[str] = Field(
        None, description="Código de erro específico, se aplicável.", example="404"
    )
    details: Optional[Any] = Field(
        None,
        description="Detalhes adicionais do erro.",
        example={"field": "email", "error": "inválido"},
    )

    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "message": "Recurso não encontrado.",
                "error_code": "404",
                "details": {"field": "email", "error": "inválido"},
            }
        }


def success_response(data: Any = None, message: Optional[str] = None) -> JSONResponse:
    logger.debug(f"✅ Resposta de sucesso criada - Mensagem: {message}")
    return JSONResponse(
        status_code=200,
        content=ApiResponse(success=True, message=message, data=data).model_dump(
            exclude_none=True
        ),
    )


def error_response(
    message: str,
    status_code: int = 400,
    error_code: Optional[str] = None,
    details: Any = None,
) -> JSONResponse:
    logger.error(
        f"❌ Resposta de erro criada - Status: {status_code}, Mensagem: {message}, Código: {error_code}"
    )
    return JSONResponse(
        status_code=status_code,
        content=ApiError(
            success=False, message=message, error_code=error_code, details=details
        ).model_dump(exclude_none=True),
    )
