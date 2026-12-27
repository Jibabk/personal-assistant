"""Confere se um pull request cumpre as condições para ser integrado.

Uso: uv run --project api python verificacao/verificar_pr.py NUMERO [--integrar]
"""

import argparse
import base64
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import fluxo

REGRAS_DE_BRANCH = Path(__file__).parents[1] / ".github/regras-de-branch.json"
PASTAS_DE_CODIGO = ("api/", "web/", "verificacao/", ".github/", ".claude/")
MUDANCA_CITADA = re.compile(r"mudança `([a-z0-9-]+)`")
APROVACAO = re.compile(r"^\*\*Aprovação:\*\* aprovada pelo mantenedor", re.MULTILINE)
TIPOS = ("Feliz", "Bloqueado")
COMENTARIO = re.compile(r"<!--.*?-->", re.DOTALL)


@dataclass(frozen=True)
class PullRequest:
    autor: str
    dono: str
    origem: str
    destino: str
    repositorio_de_origem: str
    repositorio: str
    versao: str
    corpo: str
    aberto: bool
    rascunho: bool
    sem_conflito: bool | None
    arquivos: list[str]
    verificacoes: dict[str, str | None]
    revisoes: list[str]
    proposta: str | None


# Conferências: recebem os dados prontos e devolvem o que falta.


def limpar(corpo: str) -> str:
    """Retira os comentários do modelo, que não são respostas."""
    return COMENTARIO.sub("", corpo).replace("\r\n", "\n")


def ler_secao(corpo: str, titulo: str) -> str:
    busca = re.compile(rf"^## {titulo}\n(.*?)(?=^## |\Z)", re.DOTALL | re.MULTILINE)
    secao = busca.search(limpar(corpo))
    return secao.group(1).strip() if secao else ""


def encontrar_mudanca_citada(corpo: str) -> str | None:
    citada = MUDANCA_CITADA.search(limpar(corpo))
    return citada.group(1) if citada else None


def conferir_situacao(pr: PullRequest) -> list[str]:
    erros = []
    if not pr.aberto or pr.rascunho:
        erros.append("O pull request não está aberto e pronto.")
    if pr.autor != pr.dono:
        erros.append("PR de outra pessoa depende do mantenedor.")
    if not pr.sem_conflito:
        erros.append("O GitHub não confirmou a ausência de conflitos.")
    if "CHANGES_REQUESTED" in pr.revisoes:
        erros.append("Uma revisão pediu alterações.")
    return erros


def conferir_verificacoes(pr: PullRequest, exigidas: set[str]) -> list[str]:
    erros = []
    for nome in sorted(exigidas):
        resultado = pr.verificacoes.get(nome)
        if resultado is None:
            erros.append(f"Verificação pendente: {nome}.")
        elif resultado != "success":
            erros.append(f"Verificação reprovada: {nome}.")
    return erros


def ler_cenarios(corpo: str) -> list[list[str]]:
    """Lê as linhas da tabela: cenário, tipo, teste e resultado."""
    secao = ler_secao(corpo, "Cenários e testes")
    linhas = [linha for linha in secao.splitlines() if linha.startswith("|")]
    sem_titulos = linhas[2:]
    return [[c.strip() for c in linha.split("|")[1:-1]] for linha in sem_titulos]


def esta_aprovado(cenario: list[str]) -> bool:
    if len(cenario) != 4:
        return False
    _, tipo, teste, resultado = cenario
    return tipo.startswith(TIPOS) and teste != "" and resultado == "Aprovado"


def conferir_cenarios(corpo: str) -> list[str]:
    cenarios = ler_cenarios(corpo)
    aprovados = [cenario for cenario in cenarios if esta_aprovado(cenario)]
    ausentes = [
        f"Falta um cenário aprovado do tipo {tipo}."
        for tipo in TIPOS
        if not any(cenario[1].startswith(tipo) for cenario in aprovados)
    ]
    reprovados = [
        f'Cenário sem teste aprovado: "{cenario[0]}".'
        for cenario in cenarios
        if cenario not in aprovados
    ]
    return ausentes + reprovados


def conferir_codigo(pr: PullRequest) -> list[str]:
    if not any(arquivo.startswith(PASTAS_DE_CODIGO) for arquivo in pr.arquivos):
        return []
    erros = conferir_cenarios(pr.corpo)
    if not APROVACAO.search(pr.proposta or ""):
        erros.append("O código não cita uma mudança aprovada que já esteja em dev.")
    return erros


def conferir_revisao(pr: PullRequest) -> list[str]:
    linhas = ler_secao(pr.corpo, "Revisão").splitlines()
    exigidas = {
        f"Versão revisada: {pr.versao}",
        "Resultado: sem problema em aberto",
    }
    if exigidas <= {linha.strip() for linha in linhas}:
        return []
    return ["Falta a revisão da versão atual por uma sessão nova."]


def conferir(
    pr: PullRequest, exigidas: set[str], producao_confirmada: bool = False
) -> list[str]:
    erros = conferir_situacao(pr)
    erros += fluxo.conferir(
        pr.origem, pr.destino, pr.repositorio_de_origem, pr.repositorio
    )
    erros += conferir_verificacoes(pr, exigidas)
    if not ler_secao(pr.corpo, "Provas"):
        erros.append('A seção "Provas" está vazia.')
    if pr.destino == "dev":  # depois de dev, o conteúdo já foi conferido
        erros += conferir_codigo(pr) + conferir_revisao(pr)
    if pr.destino == "producao" and not producao_confirmada:
        erros.append("producao exige a confirmação do mantenedor.")
    return erros


# Leitura dos dados no GitHub.


def ler_verificacoes_exigidas() -> set[str]:
    regras = json.loads(REGRAS_DE_BRANCH.read_text(encoding="utf-8"))["rules"]
    [regra] = [r for r in regras if r["type"] == "required_status_checks"]
    return {v["context"] for v in regra["parameters"]["required_status_checks"]}


def consultar(caminho: str, *opcoes: str) -> object:
    comando = ["gh", "api", *opcoes, f"repos/{{owner}}/{{repo}}/{caminho}"]
    resultado = subprocess.run(comando, capture_output=True, check=True)
    return json.loads(resultado.stdout)


def consultar_paginas(caminho: str, campo: str | None = None) -> list[dict]:
    itens, pagina = [], 1
    while True:
        resposta = consultar(f"{caminho}?per_page=100&page={pagina}")
        novos = resposta[campo] if campo else resposta
        itens += novos
        if len(novos) < 100:
            return itens
        pagina += 1


def ler_proposta(corpo: str) -> str | None:
    """Lê a proposta em dev, para a aprovação não vir no próprio PR."""
    citada = encontrar_mudanca_citada(corpo)
    if citada is None:
        return None
    caminho = f"openspec/changes/{citada}/proposal.md"
    try:
        arquivo = consultar(f"contents/{caminho}?ref=dev")
    except subprocess.CalledProcessError:
        return None
    return base64.b64decode(arquivo["content"]).decode("utf-8")


def listar_caminhos(arquivos: list[dict]) -> list[str]:
    """Inclui o caminho anterior dos arquivos movidos."""
    campos = ("filename", "previous_filename")
    return [arquivo[c] for arquivo in arquivos for c in campos if c in arquivo]


def resumir_execucoes(execucoes: list[dict]) -> dict[str, str | None]:
    """Quando uma verificação rodou mais de uma vez, vale a mais recente."""
    em_ordem = sorted(execucoes, key=lambda e: e["started_at"] or "")
    return {execucao["name"]: execucao["conclusion"] for execucao in em_ordem}


def ler_ultimas_revisoes(numero: int) -> list[str]:
    """Fica com a última posição de cada pessoa. Comentários não mudam a posição."""
    revisoes = consultar_paginas(f"pulls/{numero}/reviews")
    ultimas = {
        (r["user"] or {}).get("login"): r["state"]
        for r in revisoes
        if r["state"] != "COMMENTED"
    }
    return list(ultimas.values())


def ler_pull_request(numero: int) -> PullRequest:
    pr = consultar(f"pulls/{numero}")
    versao = pr["head"]["sha"]
    corpo = pr["body"] or ""
    execucoes = consultar_paginas(f"commits/{versao}/check-runs", campo="check_runs")
    return PullRequest(
        autor=pr["user"]["login"],
        dono=pr["base"]["repo"]["owner"]["login"],
        origem=pr["head"]["ref"],
        destino=pr["base"]["ref"],
        repositorio_de_origem=(pr["head"]["repo"] or {}).get("full_name", ""),
        repositorio=pr["base"]["repo"]["full_name"],
        versao=versao,
        corpo=corpo,
        aberto=pr["state"] == "open",
        rascunho=pr["draft"],
        sem_conflito=pr["mergeable"],
        arquivos=listar_caminhos(consultar_paginas(f"pulls/{numero}/files")),
        verificacoes=resumir_execucoes(execucoes),
        revisoes=ler_ultimas_revisoes(numero),
        proposta=ler_proposta(corpo),
    )


def integrar(numero: int, versao: str) -> None:
    """O GitHub recusa se a versão conferida não for mais a atual."""
    opcoes = ["-X", "PUT", "-f", "merge_method=merge", "-f", f"sha={versao}"]
    consultar(f"pulls/{numero}/merge", *opcoes)


def main() -> None:
    leitor = argparse.ArgumentParser()
    leitor.add_argument("numero", type=int)
    leitor.add_argument("--integrar", action="store_true")
    leitor.add_argument("--producao-confirmada-pelo-mantenedor", action="store_true")
    opcoes = leitor.parse_args()

    pr = ler_pull_request(opcoes.numero)
    confirmada = opcoes.producao_confirmada_pelo_mantenedor
    erros = conferir(pr, ler_verificacoes_exigidas(), confirmada)
    if erros:
        sys.exit("Integração recusada:\n" + "\n".join(f"- {erro}" for erro in erros))
    print(f"Condições cumpridas na versão {pr.versao}.")
    if opcoes.integrar:
        integrar(opcoes.numero, pr.versao)
        print(f"PR {opcoes.numero} integrado em {pr.destino}.")


if __name__ == "__main__":
    main()
