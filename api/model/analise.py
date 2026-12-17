from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Integer, String

from model.base import Base


class Analise(Base):
    """Uma análise feita pelo app.

    O @ do perfil nunca é gravado. Fica só o HMAC dele (perfil_hash) e os
    11 atributos numéricos que foram usados pelo modelo.
    """

    __tablename__ = "analise"

    id = Column(Integer, primary_key=True)
    perfil_hash = Column(String(64), nullable=False)
    foto = Column(Integer, nullable=False)
    proporcao_numeros_usuario = Column(Float, nullable=False)
    palavras_nome = Column(Integer, nullable=False)
    proporcao_numeros_nome = Column(Float, nullable=False)
    nome_igual_usuario = Column(Integer, nullable=False)
    tamanho_bio = Column(Integer, nullable=False)
    tem_link = Column(Integer, nullable=False)
    privado = Column(Integer, nullable=False)
    publicacoes = Column(Integer, nullable=False)
    seguidores = Column(Integer, nullable=False)
    seguindo = Column(Integer, nullable=False)
    resultado = Column(Integer, nullable=False)  # 1 = falso, 0 = real
    confianca = Column(Float, nullable=False)
    data_insercao = Column(DateTime, default=datetime.now)

    def __init__(self, perfil_hash, atributos, resultado, confianca):
        """Cria uma análise a partir dos atributos calculados pelo PreProcessador."""
        self.perfil_hash = perfil_hash
        self.foto = atributos["profile pic"]
        self.proporcao_numeros_usuario = atributos["nums/length username"]
        self.palavras_nome = atributos["fullname words"]
        self.proporcao_numeros_nome = atributos["nums/length fullname"]
        self.nome_igual_usuario = atributos["name==username"]
        self.tamanho_bio = atributos["description length"]
        self.tem_link = atributos["external URL"]
        self.privado = atributos["private"]
        self.publicacoes = atributos["#posts"]
        self.seguidores = atributos["#followers"]
        self.seguindo = atributos["#follows"]
        self.resultado = resultado
        self.confianca = confianca
