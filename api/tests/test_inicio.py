import os
import socket
import subprocess
import sys
import time

import pytest

from assistente.tela import tela_esta_desatualizada


@pytest.mark.cenario("Bloqueado: porta ocupada")
def test_porta_ocupada_avisa_e_encerra(tmp_path):
    with socket.create_server(("127.0.0.1", 0)) as ocupante:
        porta = str(ocupante.getsockname()[1])
        resultado = subprocess.run(
            [sys.executable, "-m", "assistente", "--porta", porta, "--sem-navegador"],
            env={**os.environ, "LOCALAPPDATA": str(tmp_path)},
            capture_output=True,
            text=True,
            timeout=30,
        )

    assert resultado.returncode == 1
    assert f"A porta {porta} já está em uso" in resultado.stderr
    assert "Traceback" not in resultado.stderr
    assert list(tmp_path.iterdir()) == []  # nem o log chegou a ser aberto


def criar_pasta_web(pasta, idade_da_tela):
    agora = time.time()
    for nome, idade in [("src/Tela.tsx", 100), ("dist/index.html", idade_da_tela)]:
        arquivo = pasta / nome
        arquivo.parent.mkdir(parents=True)
        arquivo.touch()
        os.utime(arquivo, (agora - idade, agora - idade))


def test_tela_mais_nova_que_o_codigo_e_reaproveitada(tmp_path):
    criar_pasta_web(tmp_path, idade_da_tela=50)
    assert not tela_esta_desatualizada(tmp_path)


def test_tela_mais_antiga_que_o_codigo_e_refeita(tmp_path):
    criar_pasta_web(tmp_path, idade_da_tela=200)
    assert tela_esta_desatualizada(tmp_path)


def test_tela_ausente_e_criada(tmp_path):
    assert tela_esta_desatualizada(tmp_path)
