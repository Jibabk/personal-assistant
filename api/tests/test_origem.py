import pytest
from pedidos import ler_pedidos, pedir

NAVEGACAO = {"Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document"}


def montar_origem(endereco):
    ip, porta = endereco
    return f"http://{ip}:{porta}"


@pytest.mark.cenario("Feliz: pedido da própria tela")
@pytest.mark.parametrize("nome", ["127.0.0.1", "localhost"])
def test_pedido_da_propria_tela_e_aceito(endereco_da_api, execucoes, nome):
    destino = f"{nome}:{endereco_da_api[1]}"
    cabecalhos = {
        "Host": destino,
        "Origin": f"http://{destino}",
        "Sec-Fetch-Site": "same-origin",
    }
    status, _ = pedir(endereco_da_api, "POST", "/executar", "x", cabecalhos)
    assert status == 200
    assert execucoes == [b"x"]


@pytest.mark.cenario("Bloqueado: pedido de outro site")
@pytest.mark.parametrize(
    "cabecalhos",
    [
        {"Origin": "https://outro-site.example"},
        {"Origin": "http://127.0.0.1:1"},
        {"Origin": "null"},
        {"Sec-Fetch-Site": "cross-site"},
        {"Sec-Fetch-Site": "same-site"},
        {"Sec-Fetch-Site": "cross-site", **NAVEGACAO},
    ],
)
@pytest.mark.parametrize("metodo", ["GET", "POST"])
def test_pedido_de_outro_site_e_recusado(
    endereco_da_api, pasta_de_log, execucoes, metodo, cabecalhos
):
    status, _ = pedir(endereco_da_api, metodo, "/executar", cabecalhos=cabecalhos)

    [pedido] = ler_pedidos(pasta_de_log)
    assert status == 403
    assert execucoes == []
    assert (pedido["status"], pedido["bloqueio"]) == (403, "origem")


def test_link_de_outro_site_pode_abrir_a_tela(endereco_da_api, pasta_de_log):
    cabecalhos = {"Sec-Fetch-Site": "cross-site", **NAVEGACAO}
    pedir(endereco_da_api, "GET", "/", cabecalhos=cabecalhos)
    [pedido] = ler_pedidos(pasta_de_log)
    assert "bloqueio" not in pedido


def test_formulario_de_outro_site_nao_e_enviado_para_a_tela(endereco_da_api):
    cabecalhos = {"Sec-Fetch-Site": "cross-site", **NAVEGACAO}
    assert pedir(endereco_da_api, "POST", "/", cabecalhos=cabecalhos)[0] == 403


def test_outro_site_nao_exibe_a_tela_dentro_dele(endereco_da_api):
    cabecalhos = {
        "Sec-Fetch-Site": "cross-site",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Dest": "iframe",
    }
    assert pedir(endereco_da_api, "GET", "/", cabecalhos=cabecalhos)[0] == 403


@pytest.mark.cenario("Bloqueado: endereço de destino desconhecido")
@pytest.mark.parametrize(
    "destino",
    [
        "outro-site.example",
        "127.0.0.1.outro-site.example",
        "localhost@outro.example",
        "localhost:1@outro.example",
    ],
)
def test_destino_desconhecido_e_recusado(
    endereco_da_api, pasta_de_log, execucoes, destino
):
    cabecalhos = {"Host": destino, "Origin": f"http://{destino}"}
    status, _ = pedir(endereco_da_api, "POST", "/executar", cabecalhos=cabecalhos)

    [pedido] = ler_pedidos(pasta_de_log)
    assert status == 400
    assert execucoes == []
    assert (pedido["status"], pedido["bloqueio"]) == (400, "destino")
