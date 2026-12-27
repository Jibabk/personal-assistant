"""Registra cada pedido e transforma erros internos em uma resposta segura."""

import time
import traceback
from pathlib import Path
from uuid import uuid4

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from assistente.registro import registrar


def criar_resposta_de_erro(numero: str) -> JSONResponse:
    mensagem = f"Ocorreu um erro interno. Informe o número do pedido: {numero}."
    return JSONResponse(
        {"mensagem": mensagem, "numero_do_pedido": numero}, status_code=500
    )


def descrever_erro(erro: Exception) -> dict[str, object]:
    """Descreve onde o erro ocorreu, sem o texto dele, que pode conter dados."""
    trechos = traceback.extract_tb(erro.__traceback__)
    return {
        "tipo": type(erro).__name__,
        "caminho": [f"{Path(t.filename).name}:{t.lineno} {t.name}" for t in trechos],
    }


def descrever_pedido(scope: Scope) -> dict[str, object]:
    """Usa o modelo da rota, porque o endereço recebido pode conter dados."""
    rota = scope.get("route")
    return {"metodo": scope["method"], "rota": getattr(rota, "path", None)}


class RegistroDePedidos:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        numero = uuid4().hex[:12]
        inicio = time.perf_counter()
        resultado: dict[str, object] = {"status": None}

        async def enviar(mensagem: Message) -> None:
            if mensagem["type"] == "http.response.start":
                resultado["status"] = mensagem["status"]
            await send(mensagem)

        try:
            await self.app(scope, receive, enviar)
        except Exception as erro:
            resultado["erro"] = descrever_erro(erro)
            if resultado["status"] is None:
                await criar_resposta_de_erro(numero)(scope, receive, enviar)
        finally:
            if "bloqueio" in scope:
                resultado["bloqueio"] = scope["bloqueio"]
            duracao_ms = round((time.perf_counter() - inicio) * 1000, 1)
            pedido = descrever_pedido(scope)
            registrar(
                "pedido", numero=numero, **pedido, **resultado, duracao_ms=duracao_ms
            )
