from pydantic import BaseModel


class ErrorSchema(BaseModel):
    """Formato das mensagens de erro da API."""

    mensagem: str
