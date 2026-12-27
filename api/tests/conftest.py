import threading
import time

import pytest
from fastapi import Request

from assistente.aplicacao import criar_aplicacao
from assistente.registro import configurar_log
from assistente.servidor import criar_servidor, reservar_porta

LIMITE_PARA_INICIAR = 10


def esperar_inicio(servidor, processo):
    limite = time.monotonic() + LIMITE_PARA_INICIAR
    while not servidor.started:
        if not processo.is_alive() or time.monotonic() > limite:
            raise RuntimeError("A API não iniciou.")
        time.sleep(0.01)


async def falhar_com_o_conteudo(pedido: Request):
    """Rota só dos testes: o erro carrega o conteúdo recebido."""
    conteudo = await pedido.body()
    raise RuntimeError(f"falha proposital com {conteudo.decode()}")


@pytest.fixture
def pasta_de_log(tmp_path):
    return tmp_path / "logs"


@pytest.fixture
def execucoes():
    """Guarda o conteúdo de cada pedido que chegou a ser executado."""
    return []


@pytest.fixture
def endereco_da_api(pasta_de_log, execucoes):
    """Inicia a API de verdade em uma porta livre e devolve o endereço usado."""
    configurar_log(pasta_de_log)
    aplicacao = criar_aplicacao()

    async def executar(pedido: Request):
        execucoes.append(await pedido.body())
        return "executado"

    aplicacao.api_route("/executar", methods=["GET", "POST"])(executar)
    aplicacao.post("/falhar/{item}")(falhar_com_o_conteudo)
    tomada = reservar_porta(0)
    endereco = tomada.getsockname()
    servidor = criar_servidor(aplicacao)
    processo = threading.Thread(target=servidor.run, args=[[tomada]], daemon=True)
    processo.start()
    esperar_inicio(servidor, processo)
    yield endereco
    servidor.should_exit = True
    processo.join(timeout=LIMITE_PARA_INICIAR)
