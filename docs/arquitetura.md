# Arquitetura

O sistema é uma única API, dividida em módulos com responsabilidades separadas.
As telas apenas conversam com ela. Um aplicativo ou outro canal futuro usará a
mesma API.

```mermaid
flowchart TB
  web[Telas em React] --> entrada
  web --> cadastro
  subgraph api[API em Python]
    entrada[Entrada por texto] --> cadastro[Cadastro]
    cadastro --> regras[Regras do plano, sem IA]
    regras --> avisos[Avisos]
  end
  entrada <--> ia[Serviço de IA]
  cadastro <--> banco[(Banco e arquivos)]
  avisos --> push[Notificações]
```

Nem todos os módulos existem ainda. Cada um chega com a sua mudança no OpenSpec.

## Pastas

| Pasta | Conteúdo |
| --- | --- |
| `api/` | API em Python |
| `web/` | Telas em React com TypeScript |
| `docs/` | Documentação do projeto |
| `openspec/` | Especificações e mudanças |
| `verificacao/` | Conferências usadas nos pull requests |

A API entrega a tela pela mesma porta. Assim, há um só programa para iniciar e
encerrar, e só a própria tela é aceita como origem dos pedidos. A tela consulta o
estado da API a cada 15 segundos.

## Regras de separação

- As regras do plano não acessam banco, rede nem IA.
- O acesso ao banco passa por uma camada própria.
- As chamadas de IA passam por um único ponto, para permitir trocar o fornecedor.

## Banco de dados

A estrutura cresce aos poucos. Cada mudança cria apenas os campos de que
precisa, com aprovação prévia, versão registrada e caminho de volta testado.
A fundação não tem banco.

## Log

O log responde o que aconteceu, quando e com qual resultado.

- Uma linha JSON por evento, em arquivo local fora do repositório, por 14 dias.
- Local no Windows: `%LOCALAPPDATA%\assistente\logs\assistente.log`.
- Local no Linux e no macOS: `~/.local/state/assistente/logs/assistente.log`.
- Entram: início e parada, erros, dados recusados, acessos bloqueados e mudanças.
- Nunca entram: chaves, senhas, sessões, frases digitadas e conteúdo de arquivos.
- O número do pedido aparece na mensagem de erro, para localizar o evento.
- De um erro, o log guarda o tipo e o caminho no código. O texto do erro fica de
  fora, porque pode repetir o que o usuário digitou.
- De um endereço, o log guarda só o modelo da rota, pelo mesmo motivo.

## Segurança

- A API atende somente em `127.0.0.1`.
- Pedidos de outros sites ou com nome de servidor desconhecido são recusados. Um
  link em outro site pode abrir a tela inicial, mas não consultar a API.
- Consultas (`GET`) nunca alteram dados, porque alguns navegadores não informam a
  origem delas.
- O conteúdo de um pedido pode ter até 64 KB. O limite só muda com uma nova
  especificação, por exemplo para receber arquivos.
- Toda entrada tem tipo, tamanho e valores limitados.
- Segredos ficam fora do repositório, do banco, do navegador e do log.
- Login é obrigatório antes de abrir o acesso à rede ou hospedar.
- Cada proteção tem um teste que tenta violá-la.
