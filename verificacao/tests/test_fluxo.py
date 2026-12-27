import pytest

from fluxo import conferir

REPOSITORIO = "exemplo/projeto"


@pytest.mark.parametrize(
    ("origem", "destino"),
    [
        ("feat/prazos", "dev"),
        ("fix/log", "dev"),
        ("docs/guia", "dev"),
        ("test/casos", "dev"),
        ("chore/pacotes", "dev"),
        ("dev", "main"),
        ("main", "producao"),
    ],
)
def test_etapa_correta_e_aceita(origem, destino):
    assert conferir(origem, destino, REPOSITORIO, REPOSITORIO) == []


@pytest.mark.cenario("Bloqueado: etapa pulada")
@pytest.mark.parametrize(
    ("origem", "destino"),
    [
        ("feat/prazos", "main"),
        ("feat/prazos", "producao"),
        ("dev", "producao"),
        ("main", "dev"),
        ("prazos", "dev"),
        ("feat/", "dev"),
    ],
)
def test_etapa_pulada_e_recusada(origem, destino):
    assert conferir(origem, destino, REPOSITORIO, REPOSITORIO)


def test_dev_de_outro_repositorio_nao_vai_para_main():
    assert conferir("dev", "main", "outra-pessoa/projeto", REPOSITORIO)
