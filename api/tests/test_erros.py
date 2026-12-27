import pytest
from pedidos import ler_pedidos, pedir


@pytest.mark.cenario("Feliz: erro localizável")
def test_erro_tem_o_mesmo_numero_na_resposta_e_no_log(endereco_da_api, pasta_de_log):
    status, resposta = pedir(endereco_da_api, "POST", "/falhar/1", corpo="x")

    [pedido] = ler_pedidos(pasta_de_log)

    assert status == 500
    assert pedido["numero"] == resposta["numero_do_pedido"]
    assert pedido["numero"] in resposta["mensagem"]
    assert pedido["status"] == 500
    assert pedido["erro"]["tipo"] == "RuntimeError"
    assert pedido["erro"]["caminho"][-1].startswith("conftest.py:")


@pytest.mark.cenario("Bloqueado: detalhe interno")
def test_resposta_de_erro_nao_traz_detalhes(endereco_da_api):
    _, resposta = pedir(endereco_da_api, "POST", "/falhar/1", corpo="x")

    assert resposta.keys() == {"mensagem", "numero_do_pedido"}
    texto = str(resposta)
    for detalhe in ["falha proposital", "RuntimeError", "Traceback", ".py"]:
        assert detalhe not in texto


def test_api_continua_funcionando_depois_do_erro(endereco_da_api):
    pedir(endereco_da_api, "POST", "/falhar/1", corpo="x")
    assert pedir(endereco_da_api, "GET", "/estado")[0] == 200
