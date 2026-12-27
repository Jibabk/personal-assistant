## Purpose

Garantir que nenhuma mudança avance sem especificação aprovada, testes, provas e
revisão, mesmo quando a integração é feita pela IA.

## ADDED Requirements

### Requirement: Verificação de pull requests
O repositório MUST verificar testes, segredos, especificações e ligação entre cenários e testes em cada pull request.

#### Scenario: Feliz: mudança correta
- **WHEN** um pull request cumpre todas as regras
- **THEN** todas as verificações são aprovadas

#### Scenario: Bloqueado: teste com falha
- **WHEN** um pull request contém um teste que falha
- **THEN** a verificação é reprovada e a integração fica bloqueada

#### Scenario: Bloqueado: segredo no código
- **WHEN** um pull request contém uma chave falsa de teste
- **THEN** a verificação é reprovada e a integração fica bloqueada

#### Scenario: Bloqueado: cenário sem teste
- **WHEN** uma especificação tem um cenário sem teste ligado a ele
- **THEN** a verificação é reprovada e indica o cenário

### Requirement: Integração controlada
A IA MUST integrar um pull request somente quando o verificador confirmar todas as condições.

#### Scenario: Feliz: condições cumpridas
- **WHEN** aprovação, testes, provas, revisão e fluxo de branches estão corretos
- **THEN** o verificador libera a integração

#### Scenario: Bloqueado: condição ausente
- **WHEN** há verificação pendente, prova ausente ou falta de revisão
- **THEN** o verificador recusa e informa a condição que falta

#### Scenario: Bloqueado: etapa pulada
- **WHEN** um pull request vai de uma branch de desenvolvimento direto para `main` ou `producao`
- **THEN** a verificação é reprovada

#### Scenario: Bloqueado: envio direto
- **WHEN** alguém tenta enviar código direto para `dev`, `main` ou `producao`
- **THEN** o envio é recusado
