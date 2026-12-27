from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel


class Estado(BaseModel):
    estado: Literal["ok"]


def consultar_estado() -> Estado:
    return Estado(estado="ok")


def criar_aplicacao() -> FastAPI:
    # As páginas de documentação carregam arquivos de outro site.
    aplicacao = FastAPI(title="Assistente de estudos", docs_url=None, redoc_url=None)
    aplicacao.get("/estado")(consultar_estado)
    return aplicacao
