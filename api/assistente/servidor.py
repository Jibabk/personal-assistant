import uvicorn
from fastapi import FastAPI

ENDERECO_LOCAL = "127.0.0.1"
PORTA_PADRAO = 8000


def criar_servidor(aplicacao: FastAPI, porta: int = PORTA_PADRAO) -> uvicorn.Server:
    # O log de acesso do uvicorn mostra o endereço completo, que pode conter dados.
    configuracao = uvicorn.Config(
        aplicacao, host=ENDERECO_LOCAL, port=porta, access_log=False
    )
    return uvicorn.Server(configuracao)
