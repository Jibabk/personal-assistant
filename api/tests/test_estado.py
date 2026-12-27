import pytest
from pedidos import pedir


@pytest.mark.cenario("Feliz: acesso pelo próprio computador")
def test_consulta_de_estado_responde(endereco_da_api):
    assert pedir(endereco_da_api, "GET", "/estado") == (200, {"estado": "ok"})


def test_consulta_de_estado_recusa_outro_metodo(endereco_da_api):
    status, _ = pedir(endereco_da_api, "POST", "/estado")
    assert status == 405


def test_caminho_desconhecido_e_recusado(endereco_da_api):
    status, _ = pedir(endereco_da_api, "GET", "/desconhecido")
    assert status == 404
