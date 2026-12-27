## Purpose

Permitir descobrir o que aconteceu no sistema, quando e com qual resultado, sem
guardar segredos nem dados pessoais e sem expor detalhes internos ao usuário.

## ADDED Requirements

### Requirement: Registro de eventos
O sistema MUST registrar cada pedido com número, hora, resultado e duração, sem segredos nem conteúdo digitado.

#### Scenario: Feliz: pedido registrado
- **WHEN** a API responde a um pedido
- **THEN** o log recebe uma linha com número, hora, resultado e duração

#### Scenario: Bloqueado: segredo no pedido
- **WHEN** um pedido traz uma chave falsa no endereço, no cabeçalho ou no conteúdo
- **THEN** a chave não aparece em nenhum log

### Requirement: Tratamento de erros
O sistema MUST mostrar uma mensagem clara com o número do pedido quando ocorrer um erro interno.

#### Scenario: Feliz: erro localizável
- **WHEN** ocorre um erro interno
- **THEN** a tela mostra uma mensagem com o número do pedido
- **AND** o log contém o erro com o mesmo número

#### Scenario: Bloqueado: detalhe interno
- **WHEN** ocorre um erro interno
- **THEN** a resposta não contém caminho de arquivo, código nem texto da exceção
