"""Teste de desempenho do modelo.

Avalia o modelo no mesmo conjunto de teste separado no notebook (golden dataset),
que o modelo nunca viu no treino. Se um modelo novo não atingir os limites abaixo,
o teste falha e o modelo não deve ser colocado na aplicação.

Para testar outro arquivo de modelo:
    MODELO_PATH=MachineLearning/pipelines/modelo_ruim.pkl pytest -v tests/test_modelo.py
"""
import os

import pytest

from model import PASTA_API, Avaliador, Carregador, Pipeline

# Limites definidos a partir do resultado no notebook (acurácia 0,878, precisão 0,871
# e recall 0,884 no teste), arredondados para baixo e com uns 7 pontos de folga.
# O teste tem 139 perfis, então cada erro muda as métricas em quase 1 ponto: a folga
# evita reprovar o modelo por pouca coisa, mas um modelo claramente pior não passa.
LIMITE_ACURACIA = 0.80
# Precisão da classe "falso": evita marcar perfis reais como falsos
LIMITE_PRECISAO_FALSO = 0.80
# Recall da classe "falso": evita um modelo que quase nunca acusa perfil falso
LIMITE_RECALL_FALSO = 0.80

MODELO_PATH = os.environ.get("MODELO_PATH", "MachineLearning/pipelines/checa_perfil_pipeline.pkl")
X_PATH = os.path.join(PASTA_API, "MachineLearning/data/golden_X_test.csv")
Y_PATH = os.path.join(PASTA_API, "MachineLearning/data/golden_y_test.csv")


@pytest.fixture(scope="module")
def metricas():
    modelo = Pipeline.carrega_pipeline(os.path.join(PASTA_API, MODELO_PATH))
    X_teste = Carregador.carregar_dados(X_PATH)
    y_teste = Carregador.carregar_dados(Y_PATH)["fake"]
    return Avaliador.avaliar(modelo, X_teste, y_teste)


def test_acuracia_minima(metricas):
    assert metricas["acuracia"] >= LIMITE_ACURACIA


def test_precisao_minima_classe_falso(metricas):
    assert metricas["precisao"] >= LIMITE_PRECISAO_FALSO


def test_recall_minimo_classe_falso(metricas):
    assert metricas["recall"] >= LIMITE_RECALL_FALSO
