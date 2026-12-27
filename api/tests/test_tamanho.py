import pytest
from pedidos import ler_pedidos, pedir

from assistente.protecoes import TAMANHO_MAXIMO


def enviar_em_partes(conteudo):
    """Um corpo iterável é enviado sem declarar o tamanho."""
    return iter([conteudo[:10], conteudo[10:]])


@pytest.mark.cenario("Feliz: pedido dentro do limite")
@pytest.mark.parametrize("preparar", [bytes, enviar_em_partes])
def test_pedido_no_limite_e_processado(endereco_da_api, execucoes, preparar):
    conteudo = b"x" * TAMANHO_MAXIMO
    status, _ = pedir(endereco_da_api, "POST", "/executar", preparar(conteudo))
    assert status == 200
    assert execucoes == [conteudo]


@pytest.mark.cenario("Bloqueado: pedido acima do limite")
@pytest.mark.parametrize(
    ("corpo", "cabecalhos"),
    [
        # Só declara o tamanho: a recusa chega sem esperar o conteúdo.
        (None, {"Content-Length": str(TAMANHO_MAXIMO + 1)}),
        (enviar_em_partes(b"x" * (TAMANHO_MAXIMO + 1)), {}),
    ],
    ids=["declarado", "sem tamanho declarado"],
)
def test_pedido_acima_do_limite_e_recusado(
    endereco_da_api, pasta_de_log, execucoes, corpo, cabecalhos
):
    status, _ = pedir(endereco_da_api, "POST", "/executar", corpo, cabecalhos)

    [pedido] = ler_pedidos(pasta_de_log)
    assert status == 413
    assert execucoes == []
    assert (pedido["status"], pedido["bloqueio"]) == (413, "tamanho")
