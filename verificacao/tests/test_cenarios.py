import pytest

from cenarios import conferir

FELIZ = "Feliz: tudo certo"
BLOQUEADO = "Bloqueado: algo errado"


@pytest.fixture
def raiz(tmp_path):
    """Projeto fictício com uma especificação atual de dois cenários."""
    escrever(tmp_path, "openspec/specs/exemplo/spec.md", FELIZ, BLOQUEADO)
    return tmp_path


def escrever(raiz, caminho, *cenarios):
    arquivo = raiz / caminho
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    linhas = [f"#### Scenario: {cenario}\n" for cenario in cenarios]
    arquivo.write_text("".join(linhas), encoding="utf-8")


def escrever_testes(raiz, em_python=(), em_typescript=()):
    python = raiz / "api/tests/test_exemplo.py"
    python.parent.mkdir(parents=True, exist_ok=True)
    python.write_text(
        "\n".join(
            f'@pytest.mark.cenario("{cenario}")\ndef test_{numero}():\n    pass\n'
            for numero, cenario in enumerate(em_python)
        ),
        encoding="utf-8",
    )
    typescript = raiz / "web/e2e/exemplo.spec.ts"
    typescript.parent.mkdir(parents=True, exist_ok=True)
    typescript.write_text(
        "\n".join(f'test("{c}", async () => {{}});' for c in em_typescript),
        encoding="utf-8",
    )


def test_cenarios_com_teste_sao_aceitos(raiz):
    escrever_testes(raiz, em_python=[FELIZ], em_typescript=[BLOQUEADO])
    assert conferir(raiz) == []


@pytest.mark.cenario("Bloqueado: cenário sem teste")
def test_cenario_sem_teste_e_indicado(raiz):
    escrever_testes(raiz, em_python=[FELIZ])
    assert conferir(raiz) == [f'Cenário sem teste: "{BLOQUEADO}"']


def test_teste_comentado_nao_conta(raiz):
    escrever_testes(raiz, em_python=[FELIZ])
    arquivo = raiz / "web/e2e/exemplo.spec.ts"
    arquivo.write_text(f'// test("{BLOQUEADO}", async () => {{}});', encoding="utf-8")
    assert conferir(raiz) == [f'Cenário sem teste: "{BLOQUEADO}"']


@pytest.mark.parametrize("marca", ["skip", "skipif(True)", "xfail"])
def test_teste_desativado_nao_conta(raiz, marca):
    escrever_testes(raiz, em_python=[FELIZ, BLOQUEADO])
    arquivo = raiz / "api/tests/test_exemplo.py"
    texto = arquivo.read_text(encoding="utf-8")
    desativado = texto.replace("def test_1", f"@pytest.mark.{marca}\ndef test_1")
    arquivo.write_text(desativado, encoding="utf-8")
    assert conferir(raiz) == [f'Cenário sem teste: "{BLOQUEADO}"']


def test_teste_com_nome_desconhecido_e_indicado(raiz):
    escrever_testes(raiz, em_python=[FELIZ, BLOQUEADO, "Feliz: inventado"])
    assert conferir(raiz) == ['Teste cita um cenário inexistente: "Feliz: inventado"']


@pytest.mark.parametrize(
    ("tarefas", "erros"),
    [
        ("- [x] 1.1 Pronta\n- [ ] 1.2 Falta\n", []),
        ("- [x] 1.1 Pronta\n", ['Cenário sem teste: "Feliz: novo"']),
    ],
)
def test_mudanca_em_andamento_so_e_cobrada_no_fim(raiz, tarefas, erros):
    escrever_testes(raiz, em_python=[FELIZ, BLOQUEADO])
    escrever(raiz, "openspec/changes/nova/specs/exemplo/spec.md", "Feliz: novo")
    (raiz / "openspec/changes/nova/tasks.md").write_text(tarefas, encoding="utf-8")
    assert conferir(raiz) == erros


def test_mudanca_arquivada_nao_e_cobrada(raiz):
    escrever_testes(raiz, em_python=[FELIZ, BLOQUEADO])
    antiga = "openspec/changes/archive/antiga"
    escrever(raiz, f"{antiga}/specs/exemplo/spec.md", "Feliz: antigo")
    (raiz / antiga / "tasks.md").write_text("- [x] 1.1 Pronta\n", encoding="utf-8")
    assert conferir(raiz) == []
