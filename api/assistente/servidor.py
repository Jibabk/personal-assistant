import socket
import sys

import uvicorn
from fastapi import FastAPI

ENDERECO_LOCAL = "127.0.0.1"
PORTA_PADRAO = 8000


def reservar_porta(porta: int) -> socket.socket:
    """Reserva a porta antes de iniciar o resto. Falha se ela estiver em uso."""
    tomada = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    if sys.platform == "win32":
        tomada.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
    else:
        # Permite reiniciar logo depois de encerrar.
        tomada.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        tomada.bind((ENDERECO_LOCAL, porta))
        # No Linux, só a partir daqui outra execução encontra a porta ocupada.
        tomada.listen()
    except OSError:
        tomada.close()
        raise
    return tomada


def criar_servidor(aplicacao: FastAPI) -> uvicorn.Server:
    # O log de acesso do uvicorn mostra o endereço completo, que pode conter dados.
    return uvicorn.Server(uvicorn.Config(aplicacao, access_log=False))
