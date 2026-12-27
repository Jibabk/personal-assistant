## Why

A IA poderá integrar pull requests sem perguntar. As regras que barram código sem
prova precisam existir e ser testadas antes da primeira funcionalidade.

**Aprovação:** aprovada pelo mantenedor (`Jibabk`) em 27/12/2026.

## What Changes

- Estrutura do repositório, documentos e OpenSpec.
- API local com a consulta de estado e tela que mostra a conexão.
- Log e tratamento de erros.
- Proteções do acesso local.
- Testes, verificações no GitHub, verificador de PR e trava de integração.

Ficam fora: matérias e prazos, banco de dados, IA, chave de API, login,
hospedagem e avisos.

## Capabilities

### New Capabilities

- `acesso-local`: iniciar o sistema e aceitar somente pedidos legítimos do próprio computador.
- `registro-de-log`: registrar eventos e tratar erros sem expor dados.
- `verificacao-de-mudancas`: barrar mudanças sem teste, prova ou revisão.

### Modified Capabilities

Nenhuma.

## Impact

Cria `api/`, `web/`, as verificações do GitHub e a configuração do Claude Code.
Não há usuários nem dados existentes afetados.
