"""Hook do Claude Code: impede envio direto e integração sem o verificador.

É uma trava contra engano, e não uma barreira completa: um script que faça o
mesmo pedido passa por ela. A proteção de branch no GitHub cobre o envio direto.
"""

import json
import re
import shlex
import sys

BRANCHES_PROTEGIDAS = {"dev", "main", "producao"}
INTEGRACAO = re.compile(r"\bgh\s+pr\s+merge\b|/pulls/\d+/(merge|ccr/auto_merge)\b")
SEPARADORES = re.compile(r"&&|\|\||[;|\n]")

USE_O_VERIFICADOR = (
    "Integre com: uv run --project api python verificacao/verificar_pr.py "
    "NUMERO --integrar"
)
USE_UM_PR = "dev, main e producao só recebem mudanças por pull request."


def dividir(trecho: str) -> list[str]:
    try:
        return shlex.split(trecho)
    except ValueError:  # aspas que continuam em outro trecho
        return trecho.split()


def envia_para_branch_protegida(trecho: str) -> bool:
    palavras = dividir(trecho)
    if palavras[:1] != ["git"] or "push" not in palavras:
        return False
    argumentos = palavras[palavras.index("push") + 1 :]
    destinos = {arg.split(":")[-1].removeprefix("refs/heads/") for arg in argumentos}
    return bool(destinos & BRANCHES_PROTEGIDAS)


def encontrar_bloqueio(ferramenta: str, entrada: dict) -> str | None:
    if ferramenta != "Bash":
        return USE_O_VERIFICADOR
    comando = entrada.get("command", "")
    if INTEGRACAO.search(comando):
        return USE_O_VERIFICADOR
    if any(envia_para_branch_protegida(t) for t in SEPARADORES.split(comando)):
        return USE_UM_PR
    return None


if __name__ == "__main__":
    sys.stderr.reconfigure(encoding="utf-8")
    evento = json.loads(sys.stdin.buffer.read())
    motivo = encontrar_bloqueio(evento["tool_name"], evento["tool_input"])
    if motivo:
        print(motivo, file=sys.stderr)
        sys.exit(2)  # código que o Claude Code entende como bloqueio
