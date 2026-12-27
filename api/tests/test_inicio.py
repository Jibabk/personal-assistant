import os
import queue
import socket
import subprocess
import sys
import time

import pytest

from assistente import __main__ as inicio
from assistente.servidor import reservar_porta
from assistente.tela import FalhaAoPrepararTela, preparar_tela, tela_esta_desatualizada


class ServidorDeMentira:
    def run(self, sockets):
        pass


@pytest.mark.cenario("Feliz: tudo inicia")
def test_comando_abre_a_tela_no_navegador(monkeypatch, tmp_path):
    abertos = queue.Queue()
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr(inicio, "preparar_tela", lambda: tmp_path)
    monkeypatch.setattr(inicio, "criar_servidor", lambda _: ServidorDeMentira())
    monkeypatch.setattr(inicio.webbrowser, "open", abertos.put)

    inicio.main(["--porta", "0"])

    assert abertos.get(timeout=5).startswith("http://127.0.0.1:")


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


def test_porta_e_reservada_antes_de_o_servidor_iniciar():
    with reservar_porta(0) as tomada, pytest.raises(OSError):
        reservar_porta(tomada.getsockname()[1])


@pytest.mark.parametrize("porta", ["-1", "65536", "abc"])
def test_porta_invalida_e_recusada(capsys, porta):
    with pytest.raises(SystemExit):
        inicio.main([f"--porta={porta}"])
    assert "Use um número de 0 a 65535" in capsys.readouterr().err


def test_interromper_a_preparacao_encerra_sem_erro(monkeypatch):
    def interromper():
        raise KeyboardInterrupt

    monkeypatch.setattr(inicio, "preparar_tela", interromper)
    inicio.main(["--porta", "0"])


def test_falta_do_nodejs_e_explicada(monkeypatch, tmp_path):
    monkeypatch.setattr("assistente.tela.shutil.which", lambda _: None)
    with pytest.raises(FalhaAoPrepararTela, match="Instale o Node.js"):
        preparar_tela(tmp_path)
