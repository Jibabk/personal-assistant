import http.client
import json
import time

LIMITE_DE_ESPERA = 5


def pedir(endereco, metodo, caminho, corpo=None, cabecalhos=None):
    conexao = http.client.HTTPConnection(*endereco, timeout=5)
    try:
        conexao.request(metodo, caminho, body=corpo, headers=cabecalhos or {})
        resposta = conexao.getresponse()
        return resposta.status, json.loads(resposta.read())
    finally:
        conexao.close()


def ler_pedidos(pasta_de_log, quantidade=1):
    """Lê os pedidos do log. A linha é gravada logo depois da resposta."""
    limite = time.monotonic() + LIMITE_DE_ESPERA
    while True:
        texto = (pasta_de_log / "assistente.log").read_text(encoding="utf-8")
        eventos = [json.loads(linha) for linha in texto.splitlines()]
        pedidos = [evento for evento in eventos if evento["evento"] == "pedido"]
        if len(pedidos) >= quantidade or time.monotonic() > limite:
            return pedidos
        time.sleep(0.01)
