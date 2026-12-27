import json
import subprocess
import sys
from pathlib import Path

import pytest

from hook_de_integracao import encontrar_bloqueio

HOOK = Path(__file__).parents[1] / "hook_de_integracao.py"


@pytest.mark.cenario("Bloqueado: envio direto")
@pytest.mark.parametrize(
    "comando",
    [
        "git push origin dev",
        "git push -u origin main",
        "git push origin HEAD:producao",
        "git push origin +feat/x:refs/heads/main",
        "git -C pasta push --force origin dev",
        "git push origin --delete dev",
        "cd api && git push origin dev",
        "git push origin +dev",
        "git push --all origin",
        "GIT_TRACE=1 git push origin dev",
        "(git push origin dev)",
        "if true; then git push origin main; fi",
        "git push \\\n  origin dev",
        "echo pronto\ngit push origin dev",
    ],
)
def test_envio_direto_e_bloqueado(comando):
    motivo = encontrar_bloqueio("Bash", {"command": comando}, branch_atual="feat/x")
    assert "pull request" in motivo


@pytest.mark.parametrize(
    "comando", ["git push", "git push origin", "git push -u origin HEAD"]
)
def test_envio_sem_destino_depende_da_branch_atual(comando):
    entrada = {"command": comando}
    assert encontrar_bloqueio("Bash", entrada, branch_atual="dev")
    assert encontrar_bloqueio("Bash", entrada, branch_atual="feat/x") is None


@pytest.mark.parametrize(
    "comando",
    [
        "gh pr merge 3 --squash",
        "gh -R exemplo/projeto pr merge 3",
        "gh pr -R exemplo/projeto merge 3",
        "gh api -X PUT repos/exemplo/projeto/pulls/$N/merge",
        "gh api -X PUT repos/exemplo/projeto/pulls/3/merge",
        "gh api -X PUT repos/exemplo/projeto/pulls/3/ccr/auto_merge",
    ],
)
def test_integracao_sem_o_verificador_e_bloqueada(comando):
    assert "verificar_pr.py" in encontrar_bloqueio("Bash", {"command": comando})


def test_integracao_por_outra_ferramenta_e_bloqueada():
    assert encontrar_bloqueio("mcp__github__merge_pull_request", {"pullNumber": 3})


@pytest.mark.parametrize(
    "comando",
    [
        "git push -u origin feat/dev",
        "git stash push dev",
        "git push origin feat/x # depois dev",
        'git commit -m "docs: explica gh pr merge; git push origin dev"',
        "grep -rn 'gh pr merge' docs",
        "gh api repos/exemplo/projeto/pulls/3/merge",
        "cat <<'FIM' > corpo.md\ngit push origin dev\nFIM\necho pronto",
        "git fetch origin dev",
        "git commit -m 'explica o push em dev'",
        "uv run --project api python verificacao/verificar_pr.py 3 --integrar",
        "gh api repos/exemplo/projeto/pulls/3",
    ],
)
def test_comando_comum_e_permitido(comando):
    assert encontrar_bloqueio("Bash", {"command": comando}) is None


@pytest.mark.parametrize(
    ("comando", "saida"), [("git push origin dev", 2), ("git status", 0)]
)
def test_hook_responde_ao_claude_code(comando, saida):
    evento = {"tool_name": "Bash", "tool_input": {"command": comando}}
    resultado = subprocess.run(
        [sys.executable, HOOK], input=json.dumps(evento).encode(), capture_output=True
    )
    assert resultado.returncode == saida
    assert bool(resultado.stderr) == (saida == 2)
