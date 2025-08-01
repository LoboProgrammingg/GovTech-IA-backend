from pydantic import BaseModel


class ReindexResponse(BaseModel):
    status: str
    message: str
