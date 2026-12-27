"""Confere se um pull request segue o fluxo de branches."""

import os
import re
import sys

BRANCH_DE_DESENVOLVIMENTO = re.compile(r"(feat|fix|docs|test|chore)/.+")
ORIGEM_EXIGIDA = {"main": "dev", "producao": "main"}


def conferir(
    origem: str, destino: str, repositorio_de_origem: str, repositorio: str
) -> list[str]:
    if destino == "dev":
        if BRANCH_DE_DESENVOLVIMENTO.fullmatch(origem):
            return []
        return [f"{destino} só recebe feat/, fix/, docs/, test/ ou chore/."]
    exigida = ORIGEM_EXIGIDA.get(destino)
    if origem == exigida and repositorio_de_origem == repositorio:
        return []
    return [f"{destino} só recebe a branch {exigida} deste repositório."]


if __name__ == "__main__":
    erros = conferir(
        os.environ["ORIGEM"],
        os.environ["DESTINO"],
        os.environ["REPOSITORIO_DE_ORIGEM"],
        os.environ["REPOSITORIO"],
    )
    print("\n".join(erros) or "O pull request segue o fluxo de branches.")
    sys.exit(1 if erros else 0)
