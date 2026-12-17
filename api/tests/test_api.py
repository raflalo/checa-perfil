import pytest

from app import app

PERFIL_SUSPEITO = {
    "usuario": "joao_8842917", "nome": "", "bio": "", "tem_foto": "false", "tem_link": "false",
    "privado": "false", "publicacoes": "3", "seguidores": "12", "seguindo": "980",
}


@pytest.fixture
def cliente():
    app.config["TESTING"] = True
    with app.test_client() as cliente:
        yield cliente


def test_home_redireciona_para_documentacao(cliente):
    resposta = cliente.get("/")
    assert resposta.status_code == 302


def test_analise_de_perfil_suspeito(cliente):
    resposta = cliente.post("/analise", data=PERFIL_SUSPEITO)
    assert resposta.status_code == 200
    dados = resposta.get_json()
    assert dados["resultado"] in ("falso", "real")
    assert 0.5 <= dados["confianca"] <= 1.0


def test_seguidores_negativos_sao_recusados(cliente):
    resposta = cliente.post("/analise", data={**PERFIL_SUSPEITO, "seguidores": "-1"})
    assert resposta.status_code == 422


def test_usuario_com_caracter_invalido_e_recusado(cliente):
    resposta = cliente.post("/analise", data={**PERFIL_SUSPEITO, "usuario": "<script>"})
    assert resposta.status_code == 422


def test_historico_nao_guarda_o_usuario_em_texto_puro(cliente):
    cliente.post("/analise", data=PERFIL_SUSPEITO)
    resposta = cliente.get("/analises")
    assert resposta.status_code == 200
    assert "joao_8842917" not in resposta.get_data(as_text=True)
    assert len(resposta.get_json()["analises"]) >= 1


def test_remove_analise(cliente):
    id_analise = cliente.post("/analise", data=PERFIL_SUSPEITO).get_json()["id"]
    assert cliente.delete(f"/analise?id={id_analise}").status_code == 200
    assert cliente.delete(f"/analise?id={id_analise}").status_code == 404
