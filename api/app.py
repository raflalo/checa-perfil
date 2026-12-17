import os

from flask import redirect
from flask_cors import CORS
from flask_openapi3 import Info, OpenAPI, Tag

from logger import logger
from model import PASTA_API, Analise, Pipeline, PreProcessador, Session, pseudonimiza
from schemas import (AnaliseBuscaSchema, AnaliseDelSchema, AnaliseSchema, AnaliseViewSchema, ErrorSchema,
                     ListagemAnalisesSchema, apresenta_analise, apresenta_analises)

info = Info(title="Checa Perfil API", version="1.0.0")
app = OpenAPI(__name__, info=info)
CORS(app)

home_tag = Tag(name="Documentação", description="Documentação da API (Swagger)")
analise_tag = Tag(name="Análise", description="Análise de perfis e histórico")

# O modelo é carregado uma vez, quando a API sobe. O caminho pode ser trocado
# por variável de ambiente para testar outro modelo sem mexer no código.
MODELO_PATH = os.environ.get("MODELO_PATH", "MachineLearning/pipelines/checa_perfil_pipeline.pkl")
modelo = Pipeline.carrega_pipeline(os.path.join(PASTA_API, MODELO_PATH))


@app.get("/", tags=[home_tag])
def home():
    """Redireciona para a documentação da API."""
    return redirect("/openapi/swagger")


@app.post("/analise", tags=[analise_tag],
          responses={"200": AnaliseViewSchema, "400": ErrorSchema})
def analisa_perfil(form: AnaliseSchema):
    """Analisa um perfil e diz se ele parece falso ou real.

    O resultado é gravado no histórico só com o @ pseudonimizado.
    """
    usuario = PreProcessador.limpa_usuario(form.usuario)
    atributos = PreProcessador.calcula_atributos(form)
    X = PreProcessador.preparar_form(form)

    resultado = int(modelo.predict(X)[0])
    confianca = float(modelo.predict_proba(X)[0].max())

    analise = Analise(pseudonimiza(usuario), atributos, resultado, confianca)
    session = Session()
    try:
        session.add(analise)
        session.commit()
        logger.info("Análise %s salva: resultado %s", analise.id, resultado)
        return apresenta_analise(analise), 200
    except Exception:
        session.rollback()
        logger.exception("Erro ao salvar a análise")
        return {"mensagem": "Não foi possível salvar a análise."}, 400
    finally:
        session.close()


@app.get("/analises", tags=[analise_tag],
         responses={"200": ListagemAnalisesSchema})
def lista_analises():
    """Lista o histórico de análises, da mais recente para a mais antiga."""
    session = Session()
    try:
        analises = session.query(Analise).order_by(Analise.id.desc()).all()
        return apresenta_analises(analises), 200
    finally:
        session.close()


@app.delete("/analise", tags=[analise_tag],
            responses={"200": AnaliseDelSchema, "404": ErrorSchema})
def remove_analise(query: AnaliseBuscaSchema):
    """Remove uma análise do histórico pelo id."""
    session = Session()
    try:
        removidas = session.query(Analise).filter(Analise.id == query.id).delete()
        session.commit()
    finally:
        session.close()

    if not removidas:
        return {"mensagem": "Análise não encontrada."}, 404
    logger.info("Análise %s removida", query.id)
    return {"mensagem": "Análise removida.", "id": query.id}, 200


if __name__ == "__main__":
    # debug só quando pedido de propósito, nunca ligado por padrão
    app.run(port=5001, debug=os.environ.get("FLASK_DEBUG") == "1")
