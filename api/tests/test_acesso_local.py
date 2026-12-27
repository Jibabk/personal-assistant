import socket

import pytest


def descobrir_ip_na_rede():
    """Descobre o IP deste computador na rede, sem enviar nenhum dado."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sonda:
        try:
            sonda.connect(("192.0.2.1", 9))
        except OSError:
            pytest.skip("Este computador está sem rede.")
        return sonda.getsockname()[0]


def test_api_escuta_somente_no_endereco_local(endereco_da_api):
    ip, _ = endereco_da_api
    assert ip == "127.0.0.1"


@pytest.mark.cenario("Bloqueado: acesso por outro aparelho")
def test_conexao_pelo_ip_da_rede_e_recusada(endereco_da_api):
    _, porta = endereco_da_api
    ip_na_rede = descobrir_ip_na_rede()
    with pytest.raises(OSError):
        socket.create_connection((ip_na_rede, porta), timeout=3).close()
