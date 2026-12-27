"""Confere se cada cenário das especificações tem um teste com o mesmo nome.

Os cenários de uma mudança em andamento só são cobrados quando todas as tarefas
dela estão marcadas como prontas.
"""

import ast
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CENARIO = re.compile(r"^#### Scenario: (.+?)\s*$", re.MULTILINE)
TESTE_DA_TELA = re.compile(r'^\s*test\("((?:Feliz|Bloqueado): [^"]+)"', re.MULTILINE)
MARCAS_QUE_DESATIVAM = {"skip", "skipif", "xfail"}
TAREFA_PENDENTE = re.compile(r"^\s*- \[ \]", re.MULTILINE)


def ler(arquivo: Path) -> str:
    return arquivo.read_text(encoding="utf-8")


def ler_cenarios(pasta: Path) -> set[str]:
    return {
        nome for spec in pasta.rglob("spec.md") for nome in CENARIO.findall(ler(spec))
    }


def listar_mudancas(raiz: Path) -> list[Path]:
    tarefas = (raiz / "openspec/changes").glob("*/tasks.md")
    return [arquivo.parent for arquivo in tarefas]


def ler_marcas(funcao: ast.FunctionDef) -> list[tuple[str, list[ast.expr]]]:
    """Lista nome e argumentos de cada @pytest.mark.nome(...)."""
    marcas = []
    for decorador in funcao.decorator_list:
        alvo = decorador.func if isinstance(decorador, ast.Call) else decorador
        argumentos = decorador.args if isinstance(decorador, ast.Call) else []
        if isinstance(alvo, ast.Attribute):
            marcas.append((alvo.attr, argumentos))
    return marcas


def ler_marcacoes(arquivo: Path) -> set[str]:
    """Lê os cenários citados pelos testes ativos do arquivo."""
    nomes = set()
    for funcao in ast.walk(ast.parse(ler(arquivo))):
        if not isinstance(funcao, ast.FunctionDef):
            continue
        marcas = ler_marcas(funcao)
        if any(nome in MARCAS_QUE_DESATIVAM for nome, _ in marcas):
            continue
        nomes |= {args[0].value for nome, args in marcas if nome == "cenario"}
    return nomes


def ler_testes(raiz: Path) -> set[str]:
    em_python = [*raiz.glob("api/tests/*.py"), *raiz.glob("verificacao/tests/*.py")]
    da_api = {nome for arquivo in em_python for nome in ler_marcacoes(arquivo)}
    da_tela = {
        nome
        for arquivo in raiz.glob("web/e2e/*.spec.ts")
        for nome in TESTE_DA_TELA.findall(ler(arquivo))
    }
    return da_api | da_tela


def conferir(raiz: Path) -> list[str]:
    conhecidos = ler_cenarios(raiz / "openspec/specs")
    cobrados = set(conhecidos)
    for mudanca in listar_mudancas(raiz):
        cenarios = ler_cenarios(mudanca / "specs")
        conhecidos |= cenarios
        if not TAREFA_PENDENTE.search(ler(mudanca / "tasks.md")):
            cobrados |= cenarios

    testes = ler_testes(raiz)
    sem_teste = [f'Cenário sem teste: "{nome}"' for nome in sorted(cobrados - testes)]
    inexistentes = [
        f'Teste cita um cenário inexistente: "{nome}"'
        for nome in sorted(testes - conhecidos)
    ]
    return sem_teste + inexistentes


if __name__ == "__main__":
    erros = conferir(RAIZ)
    print("\n".join(erros) or "Todos os cenários cobrados têm teste.")
    sys.exit(1 if erros else 0)
