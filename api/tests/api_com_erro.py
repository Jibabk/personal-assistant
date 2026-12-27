"""API de verdade em que a consulta de estado falha. Usada nos testes da tela."""

from assistente import __main__ as inicio
from assistente import aplicacao


def falhar():
    raise RuntimeError("falha proposital")


if __name__ == "__main__":
    aplicacao.consultar_estado = falhar
    inicio.main(["--porta", "8124", "--sem-navegador"])
