import threading
import time

import pytest

from assistente.servidor import criar_servidor

LIMITE_PARA_INICIAR = 10


def esperar_inicio(servidor, processo):
    limite = time.monotonic() + LIMITE_PARA_INICIAR
    while not servidor.started:
        if not processo.is_alive() or time.monotonic() > limite:
            raise RuntimeError("A API não iniciou.")
        time.sleep(0.01)


@pytest.fixture
def endereco_da_api():
    """Inicia a API de verdade em uma porta livre e devolve o endereço usado."""
    servidor = criar_servidor(porta=0)
    processo = threading.Thread(target=servidor.run, daemon=True)
    processo.start()
    esperar_inicio(servidor, processo)
    yield servidor.servers[0].sockets[0].getsockname()
    servidor.should_exit = True
    processo.join(timeout=LIMITE_PARA_INICIAR)
