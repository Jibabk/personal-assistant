"""Recusa pedidos de outros sites, de destino desconhecido ou grandes demais."""

from starlette.datastructures import Headers
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

NOMES_LOCAIS = {"127.0.0.1", "localhost"}
TAMANHO_MAXIMO = 64 * 1024

RECUSAS = {
    "destino": (400, "O endereço usado não pertence a este sistema."),
    "origem": (403, "Este pedido veio de outro site e foi recusado."),
    "tamanho": (413, "O conteúdo enviado é maior que o permitido."),
}


def destino_e_local(cabecalhos: Headers) -> bool:
    destinos = cabecalhos.getlist("host")
    if len(destinos) != 1:
        return False
    nome, separador, porta = destinos[0].partition(":")
    porta_valida = porta.isdigit() if separador else True
    return nome.lower() in NOMES_LOCAIS and porta_valida


def abre_a_tela(scope: Scope, cabecalhos: Headers) -> bool:
    """Um link em outro site pode abrir a tela, mas não consultar a API."""
    return (
        scope["method"] == "GET"
        and scope["path"] == "/"
        and cabecalhos.get("sec-fetch-mode") == "navigate"
        and cabecalhos.get("sec-fetch-dest") == "document"
    )


def origem_e_a_propria_tela(scope: Scope, cabecalhos: Headers) -> bool:
    origem = cabecalhos.get("origin")
    if origem is not None and origem != f"http://{cabecalhos['host']}":
        return False
    # O navegador omite Origin em alguns pedidos, mas informa a relação entre os sites.
    relacao = cabecalhos.get("sec-fetch-site", "none")
    return relacao in {"same-origin", "none"} or abre_a_tela(scope, cabecalhos)


def tamanho_declarado_e_permitido(cabecalhos: Headers) -> bool:
    return int(cabecalhos.get("content-length", 0)) <= TAMANHO_MAXIMO


def encontrar_bloqueio(scope: Scope) -> str | None:
    cabecalhos = Headers(scope=scope)
    if not destino_e_local(cabecalhos):
        return "destino"
    if not origem_e_a_propria_tela(scope, cabecalhos):
        return "origem"
    if not tamanho_declarado_e_permitido(cabecalhos):
        return "tamanho"
    return None


async def ler_ate_o_limite(receive: Receive) -> tuple[Message, bool]:
    """Junta o conteúdo em uma mensagem e informa se ele cabe no limite."""
    conteudo = b""
    while len(conteudo) <= TAMANHO_MAXIMO:
        mensagem = await receive()
        if mensagem["type"] == "http.disconnect":
            return mensagem, True
        conteudo += mensagem.get("body", b"")
        if not mensagem.get("more_body", False):
            break
    completa = {"type": "http.request", "body": conteudo, "more_body": False}
    return completa, len(conteudo) <= TAMANHO_MAXIMO


def devolver_antes(primeira: Message, receive: Receive) -> Receive:
    """Entrega à aplicação a mensagem já lida e depois as seguintes."""
    pendentes = [primeira]

    async def receber() -> Message:
        return pendentes.pop() if pendentes else await receive()

    return receber


class Protecoes:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        bloqueio = encontrar_bloqueio(scope)
        if bloqueio is None:
            mensagem, cabe_no_limite = await ler_ate_o_limite(receive)
            if cabe_no_limite:
                await self.app(scope, devolver_antes(mensagem, receive), send)
                return
            bloqueio = "tamanho"

        scope["bloqueio"] = bloqueio  # lido pelo registro de pedidos
        status, texto = RECUSAS[bloqueio]
        resposta = JSONResponse({"mensagem": texto}, status_code=status)
        await resposta(scope, receive, send)
