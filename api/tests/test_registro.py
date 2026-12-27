import json
import os
import time
from datetime import datetime

import pytest
from pedidos import ler_pedidos, pedir

from assistente.registro import configurar_log, escolher_pasta_de_log

CHAVE_FALSA = "chave-falsa-123456"
UM_DIA = 24 * 60 * 60


@pytest.mark.cenario("Feliz: pedido registrado")
def test_pedido_gera_uma_linha(endereco_da_api, pasta_de_log):
    pedir(endereco_da_api, "GET", "/estado")

    [pedido] = ler_pedidos(pasta_de_log)

    assert pedido["numero"]
    assert datetime.fromisoformat(pedido["hora"]).tzinfo
    assert (pedido["metodo"], pedido["rota"]) == ("GET", "/estado")
    assert pedido["status"] == 200
    assert pedido["duracao_ms"] >= 0


def test_cada_pedido_tem_um_numero(endereco_da_api, pasta_de_log):
    pedir(endereco_da_api, "GET", "/estado")
    pedir(endereco_da_api, "GET", "/desconhecido")

    primeiro, segundo = ler_pedidos(pasta_de_log, quantidade=2)

    assert primeiro["numero"] != segundo["numero"]
    assert (segundo["rota"], segundo["status"]) == (None, 404)


@pytest.mark.cenario("Bloqueado: segredo no pedido")
@pytest.mark.parametrize("caminho", ["/estado", "/falhar/{}", "/{}"])
def test_segredo_nao_aparece_em_nenhum_log(
    capfd, endereco_da_api, pasta_de_log, caminho
):
    pedir(
        endereco_da_api,
        "POST",
        f"{caminho.format(CHAVE_FALSA)}?chave={CHAVE_FALSA}",
        corpo=CHAVE_FALSA,
        cabecalhos={"Authorization": f"Bearer {CHAVE_FALSA}"},
    )

    assert len(ler_pedidos(pasta_de_log)) == 1
    arquivos = "".join(arq.read_text("utf-8") for arq in pasta_de_log.iterdir())
    terminal = "".join(capfd.readouterr())
    assert "Started server process" in terminal
    assert CHAVE_FALSA not in arquivos
    assert CHAVE_FALSA not in terminal


def test_inicio_da_api_e_registrado(endereco_da_api, pasta_de_log):
    primeira_linha = (
        (pasta_de_log / "assistente.log").read_text("utf-8").splitlines()[0]
    )
    assert json.loads(primeira_linha)["evento"] == "inicio"


def test_log_com_mais_de_14_dias_e_apagado(tmp_path):
    antigo = tmp_path / "assistente.log.2026-01-01"
    recente = tmp_path / "assistente.log.2026-01-03"
    for arquivo, dias in [(antigo, 15), (recente, 13)]:
        arquivo.write_text("{}\n")
        data = time.time() - dias * UM_DIA
        os.utime(arquivo, (data, data))

    configurar_log(tmp_path)

    assert not antigo.exists()
    assert recente.exists()


def test_pasta_no_windows(monkeypatch, tmp_path):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    assert escolher_pasta_de_log() == tmp_path / "assistente" / "logs"
