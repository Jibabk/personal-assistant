import argparse
import sys
import threading
import webbrowser
from contextlib import suppress
from socket import socket

from assistente.aplicacao import criar_aplicacao
from assistente.registro import configurar_log, escolher_pasta_de_log
from assistente.servidor import (
    ENDERECO_LOCAL,
    PORTA_PADRAO,
    criar_servidor,
    reservar_porta,
)
from assistente.tela import FalhaAoPrepararTela, entregar_tela, preparar_tela


def ler_opcoes(argumentos: list[str] | None) -> argparse.Namespace:
    leitor = argparse.ArgumentParser(prog="assistente")
    leitor.add_argument("--porta", type=int, default=PORTA_PADRAO)
    leitor.add_argument("--sem-navegador", action="store_true")
    return leitor.parse_args(argumentos)


def abrir_navegador(endereco: str) -> None:
    threading.Thread(target=webbrowser.open, args=[endereco], daemon=True).start()


def iniciar(tomada: socket, com_navegador: bool) -> None:
    pasta_da_tela = preparar_tela()
    configurar_log(escolher_pasta_de_log())
    aplicacao = criar_aplicacao()
    entregar_tela(aplicacao, pasta_da_tela)

    tomada.listen()  # o navegador já pode conectar e aguardar a resposta
    endereco = f"http://{ENDERECO_LOCAL}:{tomada.getsockname()[1]}"
    print(f"Assistente em {endereco}. Pressione Ctrl+C para encerrar.", flush=True)
    if com_navegador:
        abrir_navegador(endereco)
    with suppress(KeyboardInterrupt):  # Ctrl+C é a forma normal de encerrar
        criar_servidor(aplicacao).run(sockets=[tomada])


def main(argumentos: list[str] | None = None) -> None:
    opcoes = ler_opcoes(argumentos)
    try:
        tomada = reservar_porta(opcoes.porta)
    except OSError:
        sys.exit(
            f"A porta {opcoes.porta} já está em uso ou não está disponível. "
            "Feche o outro programa ou escolha outra com --porta."
        )
    try:
        iniciar(tomada, com_navegador=not opcoes.sem_navegador)
    except FalhaAoPrepararTela as falha:
        sys.exit(str(falha))
    finally:
        tomada.close()


if __name__ == "__main__":
    main()
