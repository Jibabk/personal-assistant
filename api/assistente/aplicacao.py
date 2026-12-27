from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel

from assistente.pedidos import RegistroDePedidos
from assistente.protecoes import Protecoes
from assistente.registro import registrar


class Estado(BaseModel):
    estado: Literal["ok"]


def consultar_estado() -> Estado:
    return Estado(estado="ok")


@asynccontextmanager
async def registrar_inicio_e_parada(_: FastAPI) -> AsyncIterator[None]:
    registrar("inicio")
    yield
    registrar("parada")


def criar_aplicacao() -> FastAPI:
    # As páginas de documentação carregam arquivos de outro site.
    aplicacao = FastAPI(
        title="Assistente de estudos",
        docs_url=None,
        redoc_url=None,
        lifespan=registrar_inicio_e_parada,
    )
    aplicacao.add_middleware(Protecoes)
    aplicacao.add_middleware(RegistroDePedidos)  # o último envolve os demais
    aplicacao.get("/estado")(consultar_estado)
    return aplicacao
