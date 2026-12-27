from contextlib import suppress

from assistente.aplicacao import criar_aplicacao
from assistente.registro import configurar_log, escolher_pasta_de_log
from assistente.servidor import criar_servidor


def main() -> None:
    configurar_log(escolher_pasta_de_log())
    with suppress(KeyboardInterrupt):  # Ctrl+C é a forma normal de encerrar
        criar_servidor(criar_aplicacao()).run()


if __name__ == "__main__":
    main()
