"""Hook do Claude Code: impede envio direto e integração sem o verificador.

É uma trava contra engano, e não uma barreira completa: um script que faça o
mesmo pedido passa por ela. A proteção de branch no GitHub cobre o envio direto.
"""

import json
import re
import shlex
import subprocess
import sys

BRANCHES_PROTEGIDAS = {"dev", "main", "producao"}
INTEGRACAO = re.compile(r"/pulls/[^/]+/(merge|ccr/auto_merge)$")
TEXTO_EMBUTIDO = re.compile(
    r"(<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n).*?^\s*\2$", re.S | re.M
)
SEPARADORES = "();<>|&\n"
ANTES_DO_COMANDO = re.compile(r"(if|then|do|else|elif|while|!|\{|time|\w+=.*)")
OPCOES_COM_VALOR = {"-C", "-c", "-R", "--repo"}

USE_O_VERIFICADOR = (
    "Integre com: uv run --project api python verificacao/verificar_pr.py "
    "NUMERO --integrar"
)
USE_UM_PR = "dev, main e producao só recebem mudanças por pull request."


def separar_palavras(texto: str) -> list[str]:
    leitor = shlex.shlex(texto, posix=True, punctuation_chars=SEPARADORES)
    leitor.whitespace = " \t\r"
    leitor.whitespace_split = True
    leitor.commenters = ""
    try:
        return list(leitor)
    except ValueError:  # aspas sem par
        return texto.replace("\n", " ; ").split()


def retirar_comentario(palavras: list[str]) -> list[str]:
    inicio = next((i for i, p in enumerate(palavras) if p.startswith("#")), None)
    return palavras[:inicio]


def dividir_em_comandos(texto: str) -> list[list[str]]:
    texto = TEXTO_EMBUTIDO.sub(r"\1", texto).replace("\\\n", " ")
    comandos: list[list[str]] = [[]]
    for palavra in separar_palavras(texto):
        if set(palavra) <= set(SEPARADORES):
            comandos.append([])
        elif comandos[-1] or not ANTES_DO_COMANDO.fullmatch(palavra):
            comandos[-1].append(palavra)
    return [retirar_comentario(comando) for comando in comandos if comando]


def retirar_opcoes(palavras: list[str]) -> list[str]:
    restantes, pular = [], False
    for palavra in palavras:
        if pular:
            pular = False
        elif palavra in OPCOES_COM_VALOR:
            pular = True
        elif not palavra.startswith("-"):
            restantes.append(palavra)
    return restantes


def envia_para_branch_protegida(comando: list[str], branch_atual: str) -> bool:
    argumentos = retirar_opcoes(comando[1:])
    if comando[0] != "git" or argumentos[:1] != ["push"]:
        return False
    if {"--all", "--mirror"} & set(comando):
        return True
    destinos = {
        referencia.split(":")[-1].lstrip("+").removeprefix("refs/heads/")
        for referencia in argumentos[2:] or ["HEAD"]
    }
    if "HEAD" in destinos:
        destinos.add(branch_atual)
    return bool(destinos & BRANCHES_PROTEGIDAS)


def integra_pull_request(comando: list[str]) -> bool:
    if comando[0] != "gh":
        return False
    if retirar_opcoes(comando[1:])[:2] == ["pr", "merge"]:
        return True
    altera = any(palavra.startswith(("-X", "--method")) for palavra in comando)
    return altera and any(INTEGRACAO.search(palavra) for palavra in comando)


def encontrar_bloqueio(
    ferramenta: str, entrada: dict, branch_atual: str = ""
) -> str | None:
    if ferramenta != "Bash":
        return USE_O_VERIFICADOR
    comandos = dividir_em_comandos(entrada.get("command", ""))
    if any(integra_pull_request(comando) for comando in comandos):
        return USE_O_VERIFICADOR
    if any(envia_para_branch_protegida(c, branch_atual) for c in comandos):
        return USE_UM_PR
    return None


def ler_branch_atual(pasta: str | None) -> str:
    comando = ["git", "branch", "--show-current"]
    resultado = subprocess.run(comando, cwd=pasta, capture_output=True, text=True)
    return resultado.stdout.strip()


def main() -> None:
    sys.stderr.reconfigure(encoding="utf-8")
    evento = json.loads(sys.stdin.buffer.read())
    branch_atual = ler_branch_atual(evento.get("cwd"))
    motivo = encontrar_bloqueio(evento["tool_name"], evento["tool_input"], branch_atual)
    if motivo:
        print(motivo, file=sys.stderr)
        sys.exit(2)  # código que o Claude Code entende como bloqueio


if __name__ == "__main__":
    main()
