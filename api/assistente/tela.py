"""Prepara os arquivos da tela e os entrega pela mesma porta da API."""

import mimetypes
import shutil
import subprocess
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.responses import Response

PASTA_WEB = Path(__file__).resolve().parents[2] / "web"
FONTES_DA_TELA = ["src/**/*", "index.html", "package-lock.json", "*.config.ts"]


class FalhaAoPrepararTela(Exception):
    pass


class ArquivosDaTela(StaticFiles):
    def file_response(self, *args, **kwargs) -> Response:
        resposta = super().file_response(*args, **kwargs)
        # Sem isso, o navegador pode mostrar a versão anterior da tela.
        resposta.headers["Cache-Control"] = "no-cache"
        return resposta


def mais_recente(arquivos: list[Path]) -> float:
    return max((arquivo.stat().st_mtime for arquivo in arquivos), default=0)


def tela_esta_desatualizada(pasta_web: Path) -> bool:
    pagina = pasta_web / "dist" / "index.html"
    fontes = [fonte for padrao in FONTES_DA_TELA for fonte in pasta_web.glob(padrao)]
    return not pagina.exists() or mais_recente(fontes) > pagina.stat().st_mtime


def pacotes_estao_desatualizados(pasta_web: Path) -> bool:
    instalados = pasta_web / "node_modules" / ".package-lock.json"
    pedidos = pasta_web / "package-lock.json"
    return not instalados.exists() or mais_recente([pedidos]) > mais_recente(
        [instalados]
    )


def executar_npm(pasta_web: Path, *argumentos: str) -> None:
    npm = shutil.which("npm")
    if npm is None:
        raise FalhaAoPrepararTela("Instale o Node.js 22.20 ou mais recente.")
    if subprocess.run([npm, *argumentos], cwd=pasta_web).returncode != 0:
        raise FalhaAoPrepararTela(
            "Não foi possível preparar a tela. Veja o erro acima."
        )


def preparar_tela(pasta_web: Path = PASTA_WEB) -> Path:
    if tela_esta_desatualizada(pasta_web):
        if pacotes_estao_desatualizados(pasta_web):
            executar_npm(pasta_web, "ci")
        executar_npm(pasta_web, "run", "build")
    return pasta_web / "dist"


def entregar_tela(aplicacao: FastAPI, pasta: Path) -> None:
    # No Windows, o tipo pode vir errado do registro e o navegador recusa o arquivo.
    mimetypes.add_type("text/javascript", ".js")
    aplicacao.mount("/", ArquivosDaTela(directory=pasta, html=True))
