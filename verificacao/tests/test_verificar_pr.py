from dataclasses import replace

import pytest

from verificar_pr import PullRequest, conferir, ler_verificacoes_exigidas

EXIGIDAS = {"API", "Segredos"}
VERSAO = "a" * 40
CORPO = f"""## O que muda

Tarefa 1.1 da mudança `exemplo`.

## Cenários e testes

| Cenário | Tipo | Teste | Resultado |
| --- | --- | --- | --- |
| Prazo salvo | Feliz | `test_salva` | Aprovado |
| Prazo sem data | Bloqueado | `test_recusa` | Aprovado |

## Provas

`uv run pytest`: 2 passed.

## Revisão

Versão revisada: {VERSAO}
Resultado: sem problema em aberto
"""

PRONTO = PullRequest(
    autor="mantenedor",
    dono="mantenedor",
    origem="feat/exemplo",
    destino="dev",
    repositorio_de_origem="mantenedor/projeto",
    repositorio="mantenedor/projeto",
    versao=VERSAO,
    corpo=CORPO,
    aberto=True,
    rascunho=False,
    sem_conflito=True,
    arquivos=["api/assistente/prazos.py"],
    verificacoes={"API": "success", "Segredos": "success"},
    revisoes=[],
    proposta="**Aprovação:** aprovada pelo mantenedor em 01/01/2026.",
)


def conferir_com(**mudancas):
    return conferir(replace(PRONTO, **mudancas), EXIGIDAS)


@pytest.mark.cenario("Feliz: condições cumpridas")
@pytest.mark.cenario("Feliz: mudança correta")
def test_pr_completo_e_liberado():
    assert conferir(PRONTO, EXIGIDAS) == []


@pytest.mark.cenario("Bloqueado: teste com falha")
def test_verificacao_reprovada_bloqueia():
    verificacoes = {"API": "failure", "Segredos": "success"}
    assert conferir_com(verificacoes=verificacoes) == ["Verificação reprovada: API."]


@pytest.mark.cenario("Bloqueado: segredo no código")
def test_segredo_encontrado_bloqueia():
    verificacoes = {"API": "success", "Segredos": "failure"}
    erros = conferir_com(verificacoes=verificacoes)
    assert erros == ["Verificação reprovada: Segredos."]


@pytest.mark.cenario("Bloqueado: condição ausente")
@pytest.mark.parametrize(
    ("mudancas", "erro"),
    [
        ({"verificacoes": {"API": "success"}}, "Verificação pendente: Segredos."),
        (
            {"verificacoes": {"API": "success", "Segredos": None}},
            "Verificação pendente: Segredos.",
        ),
        (
            {
                "corpo": CORPO.replace(
                    "`uv run pytest`: 2 passed.", "<!-- preencher -->"
                )
            },
            'A seção "Provas" está vazia.',
        ),
        (
            {"corpo": CORPO.replace("| Bloqueado |", "| Feliz |")},
            "Falta um cenário aprovado do tipo Bloqueado.",
        ),
        (
            {"corpo": CORPO.replace("| `test_salva` | Aprovado |", "| | Pendente |")},
            "Falta um cenário aprovado do tipo Feliz.",
        ),
        (
            {"corpo": CORPO.split("## Revisão")[0]},
            "Falta a revisão da versão atual por uma sessão nova.",
        ),
        ({"versao": "b" * 40}, "Falta a revisão da versão atual por uma sessão nova."),
        (
            {"corpo": CORPO.replace("sem problema em aberto", "há problemas")},
            "Falta a revisão da versão atual por uma sessão nova.",
        ),
        (
            {"proposta": "**Aprovação:** pendente."},
            "O código não cita uma mudança aprovada que já esteja em dev.",
        ),
        (
            {"proposta": None},
            "O código não cita uma mudança aprovada que já esteja em dev.",
        ),
        ({"revisoes": ["CHANGES_REQUESTED"]}, "Uma revisão pediu alterações."),
        ({"sem_conflito": None}, "O GitHub não confirmou a ausência de conflitos."),
        ({"rascunho": True}, "O pull request não está aberto e pronto."),
        ({"autor": "outra-pessoa"}, "PR de outra pessoa depende do mantenedor."),
    ],
)
def test_condicao_ausente_e_informada(mudancas, erro):
    assert conferir_com(**mudancas) == [erro]


def test_documento_nao_exige_mudanca_nem_cenarios():
    corpo = CORPO.replace("| --- | --- | --- | --- |", "")
    assert conferir_com(arquivos=["docs/guia.md"], proposta=None, corpo=corpo) == []


def test_etapa_pulada_e_informada():
    assert conferir_com(destino="main") == [
        "main só recebe a branch dev deste repositório."
    ]


def test_dev_para_main_dispensa_nova_revisao():
    corpo = "## Provas\n\nVerificações aprovadas.\n"
    assert conferir_com(origem="dev", destino="main", corpo=corpo) == []


def test_producao_exige_confirmacao_do_mantenedor():
    corpo = "## Provas\n\nVerificações aprovadas.\n"
    pedido = {"origem": "main", "destino": "producao", "corpo": corpo}
    assert conferir_com(**pedido) == ["producao exige a confirmação do mantenedor."]
    confirmado = replace(PRONTO, **pedido)
    assert conferir(confirmado, EXIGIDAS, producao_confirmada=True) == []


def test_verificacoes_exigidas_vem_da_regra_de_branch():
    assert {"Segredos", "Especificações e fluxo"} <= ler_verificacoes_exigidas()
