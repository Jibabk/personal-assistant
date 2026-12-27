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


def ler_marcacoes(arquivo: Path) -> set[str]:
    """Lê os nomes usados em @pytest.mark.cenario("...")."""
    return {
        no.args[0].value
        for no in ast.walk(ast.parse(ler(arquivo)))
        if isinstance(no, ast.Call)
        and isinstance(no.func, ast.Attribute)
        and no.func.attr == "cenario"
        and no.args
        and isinstance(no.args[0], ast.Constant)
    }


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
