## Purpose

Permitir o uso do sistema no próprio computador e recusar pedidos vindos de outros
aparelhos, de outros sites ou acima do tamanho permitido.

## ADDED Requirements

### Requirement: Início local
O sistema MUST iniciar a API e a tela com um único comando e mostrar o estado da conexão.

#### Scenario: Feliz: tudo inicia
- **WHEN** o usuário executa o comando de início
- **THEN** a tela abre e mostra "API conectada"

#### Scenario: Bloqueado: porta ocupada
- **WHEN** a porta necessária já está em uso
- **THEN** o sistema informa qual porta está ocupada
- **AND** encerra sem deixar nenhuma parte em execução

### Requirement: Acesso só pelo próprio computador
A API MUST aceitar conexões somente do computador em que está em execução.

#### Scenario: Feliz: acesso pelo próprio computador
- **WHEN** a tela no mesmo computador consulta a API
- **THEN** a API responde

#### Scenario: Bloqueado: acesso por outro aparelho
- **WHEN** alguém tenta conectar pelo endereço do computador na rede
- **THEN** a conexão é recusada

### Requirement: Origem dos pedidos
A API MUST recusar pedidos de origem ou endereço de destino desconhecidos.

#### Scenario: Feliz: pedido da própria tela
- **WHEN** a tela do sistema envia um pedido
- **THEN** a API aceita o pedido

#### Scenario: Bloqueado: pedido de outro site
- **WHEN** um site diferente envia um pedido à API local
- **THEN** a API recusa o pedido sem executá-lo
- **AND** o log registra o bloqueio

#### Scenario: Bloqueado: endereço de destino desconhecido
- **WHEN** um pedido chega com um nome de servidor que não é o local
- **THEN** a API recusa o pedido sem executá-lo
- **AND** o log registra o bloqueio

### Requirement: Tamanho dos pedidos
A API MUST recusar pedidos maiores que o limite antes de processar o conteúdo.

#### Scenario: Feliz: pedido dentro do limite
- **WHEN** um pedido tem tamanho permitido
- **THEN** a API processa o pedido

#### Scenario: Bloqueado: pedido acima do limite
- **WHEN** um pedido ultrapassa o limite, com ou sem tamanho declarado
- **THEN** a API recusa o pedido sem processar o conteúdo
- **AND** o log registra o bloqueio
