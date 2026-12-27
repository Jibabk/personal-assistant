# 0006: Tela e API na mesma porta

**Situação:** decidida pela IA durante a fundação, em 27/12/2026. Pode ser revista.

**Decisão:** a API entrega os arquivos da tela já montados, em `127.0.0.1:8000`.

**Motivo:** o usuário inicia e encerra um único programa, e a API pode recusar
qualquer origem que não seja ela mesma.

**Consequência:** alterar a tela exige montá-la de novo, o que o comando de início
faz sozinho. Um servidor de desenvolvimento separado pode ser incluído depois.
