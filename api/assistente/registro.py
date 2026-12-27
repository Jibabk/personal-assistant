"""Log do sistema: uma linha JSON por evento, em arquivo local."""

import json
import logging
import os
import time
from datetime import datetime
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

NOME_DO_ARQUIVO = "assistente.log"
DIAS_GUARDADOS = 14
SEGUNDOS_POR_DIA = 24 * 60 * 60

registrador = logging.getLogger("assistente")


class FormatoJson(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        hora = datetime.fromtimestamp(record.created).astimezone()
        linha = {
            "hora": hora.isoformat(timespec="milliseconds"),
            "evento": record.getMessage(),
            **getattr(record, "dados", {}),
        }
        return json.dumps(linha, ensure_ascii=False)


def escolher_pasta_de_log() -> Path:
    """Usa a pasta de dados do usuário, fora do repositório."""
    pasta_no_windows = os.environ.get("LOCALAPPDATA")
    if pasta_no_windows:
        return Path(pasta_no_windows) / "assistente" / "logs"
    return Path.home() / ".local" / "state" / "assistente" / "logs"


def apagar_logs_antigos(pasta: Path) -> None:
    """Cobre os dias em que a API ficou desligada e o arquivo não girou."""
    limite = time.time() - DIAS_GUARDADOS * SEGUNDOS_POR_DIA
    for arquivo in pasta.glob(f"{NOME_DO_ARQUIVO}*"):
        if arquivo.stat().st_mtime < limite:
            arquivo.unlink()


def criar_saida(pasta: Path) -> logging.Handler:
    saida = TimedRotatingFileHandler(
        pasta / NOME_DO_ARQUIVO,
        when="midnight",
        backupCount=DIAS_GUARDADOS - 1,  # o arquivo do dia completa o período
        encoding="utf-8",
    )
    saida.setFormatter(FormatoJson())
    return saida


def configurar_log(pasta: Path) -> None:
    for saida_anterior in list(registrador.handlers):
        registrador.removeHandler(saida_anterior)
        saida_anterior.close()
    pasta.mkdir(parents=True, exist_ok=True)
    apagar_logs_antigos(pasta)
    registrador.addHandler(criar_saida(pasta))
    registrador.setLevel(logging.INFO)
    registrador.propagate = False


def registrar(evento: str, **dados: object) -> None:
    registrador.info(evento, extra={"dados": dados})
