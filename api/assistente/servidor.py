import uvicorn

from assistente.aplicacao import criar_aplicacao

ENDERECO_LOCAL = "127.0.0.1"
PORTA_PADRAO = 8000


def criar_servidor(porta: int = PORTA_PADRAO) -> uvicorn.Server:
    configuracao = uvicorn.Config(criar_aplicacao(), host=ENDERECO_LOCAL, port=porta)
    return uvicorn.Server(configuracao)
