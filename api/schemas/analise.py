from datetime import datetime
from typing import List

from pydantic import BaseModel, Field

from model.analise import Analise


class AnaliseSchema(BaseModel):
    """Dados do perfil como aparecem na página do Instagram.

    Os limites seguem os do próprio Instagram e barram entradas absurdas antes
    de chegarem ao modelo.
    """

    usuario: str = Field(..., pattern=r"^@?[A-Za-z0-9._]{1,30}$", examples=["joao_8842917"],
                         description="Nome de usuário, com ou sem @")
    nome: str = Field("", max_length=64, examples=[""], description="Nome que aparece no perfil")
    bio: str = Field("", max_length=150, examples=[""])
    tem_foto: bool = Field(..., examples=[False])
    tem_link: bool = Field(False, examples=[False], description="Tem link na bio")
    privado: bool = Field(False, examples=[False])
    publicacoes: int = Field(..., ge=0, le=1_000_000, examples=[3])
    seguidores: int = Field(..., ge=0, le=1_000_000_000, examples=[12])
    seguindo: int = Field(..., ge=0, le=1_000_000, examples=[980])


class AnaliseBuscaSchema(BaseModel):
    """Busca de uma análise pelo id."""

    id: int = Field(..., ge=1)


class AnaliseViewSchema(BaseModel):
    """Como uma análise é devolvida. Não tem @, nome nem bio."""

    id: int
    perfil_hash: str
    seguidores: int
    seguindo: int
    publicacoes: int
    resultado: str
    confianca: float
    data_insercao: datetime


class ListagemAnalisesSchema(BaseModel):
    analises: List[AnaliseViewSchema]


class AnaliseDelSchema(BaseModel):
    mensagem: str
    id: int


def apresenta_analise(analise: Analise):
    """Monta o dicionário de resposta de uma análise."""
    return {
        "id": analise.id,
        "perfil_hash": analise.perfil_hash,
        "seguidores": analise.seguidores,
        "seguindo": analise.seguindo,
        "publicacoes": analise.publicacoes,
        "resultado": "falso" if analise.resultado == 1 else "real",
        "confianca": round(analise.confianca, 4),
        "data_insercao": analise.data_insercao.isoformat(),
    }


def apresenta_analises(analises: List[Analise]):
    return {"analises": [apresenta_analise(analise) for analise in analises]}
