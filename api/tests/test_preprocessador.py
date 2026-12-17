"""Testes do cálculo dos atributos a partir dos dados do perfil.

Os casos foram escolhidos por classes de equivalência (@ sem números, só com
números, misto; nome vazio ou preenchido) e valores limite (bio com 0 e com
150 caracteres, que é o máximo do Instagram).
"""
import pytest

from model import PreProcessador
from model.preprocessador import ATRIBUTOS
from schemas import AnaliseSchema


def perfil(**dados):
    base = {"usuario": "maria", "nome": "Maria Silva", "bio": "", "tem_foto": True,
            "tem_link": False, "privado": False, "publicacoes": 10, "seguidores": 100, "seguindo": 100}
    base.update(dados)
    return AnaliseSchema(**base)


@pytest.mark.parametrize("usuario, esperado", [
    ("maria", 0.0),          # sem números
    ("12345", 1.0),          # só números
    ("ana123", 0.5),         # misto
    ("@ana123", 0.5),        # o @ do começo não conta
    ("joao_8842917", 0.58),  # arredonda com 2 casas, como no dataset
])
def test_proporcao_de_numeros_no_usuario(usuario, esperado):
    atributos = PreProcessador.calcula_atributos(perfil(usuario=usuario))
    assert atributos["nums/length username"] == esperado


def test_nome_vazio():
    atributos = PreProcessador.calcula_atributos(perfil(nome=""))
    assert atributos["fullname words"] == 0
    assert atributos["nums/length fullname"] == 0.0
    assert atributos["name==username"] == 0


def test_nome_igual_ao_usuario_ignora_maiusculas_e_espacos():
    atributos = PreProcessador.calcula_atributos(perfil(usuario="mariasilva", nome="Maria Silva"))
    assert atributos["name==username"] == 1


def test_nome_diferente_do_usuario():
    atributos = PreProcessador.calcula_atributos(perfil(usuario="maria", nome="Maria Silva"))
    assert atributos["name==username"] == 0


@pytest.mark.parametrize("tamanho", [0, 1, 149, 150])
def test_tamanho_da_bio_nos_limites(tamanho):
    atributos = PreProcessador.calcula_atributos(perfil(bio="a" * tamanho))
    assert atributos["description length"] == tamanho


def test_bio_acima_do_limite_e_recusada():
    with pytest.raises(ValueError):
        perfil(bio="a" * 151)


def test_booleanos_viram_0_e_1():
    atributos = PreProcessador.calcula_atributos(perfil(tem_foto=False, tem_link=True, privado=True))
    assert (atributos["profile pic"], atributos["external URL"], atributos["private"]) == (0, 1, 1)


def test_preparar_form_respeita_a_ordem_das_colunas_do_treino():
    X = PreProcessador.preparar_form(perfil())
    assert list(X.columns) == ATRIBUTOS
    assert X.shape == (1, 11)
