from pydantic import BaseModel, Field


class ErroSchema(BaseModel):
    """Resposta da API quando a requisição não pode ser atendida."""

    mensagem: str = Field(description="Explicação do erro para quem chamou a API")
