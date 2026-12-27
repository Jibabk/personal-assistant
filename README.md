# personal-assistant

Assistente pessoal de estudos que organiza matérias, provas, entregas e prazos.
Roda localmente, com API em Python e telas em React.

> Projeto em construção. Por enquanto, só a API com a consulta de estado funciona.

## Como executar a API

Requer o [uv](https://docs.astral.sh/uv/). Ele instala o Python e as dependências.

```
cd api
uv run python -m assistente
```

Abra <http://127.0.0.1:8000/estado>. A resposta esperada é `{"estado":"ok"}`.
Para encerrar, pressione Ctrl+C.

## O que ele faz e o que não faz

O assistente organiza apenas o que o usuário informa. Ele não gera provas,
questões, resumos ou explicações. Veja [docs/produto.md](docs/produto.md).

## Documentação

| Assunto | Local |
| --- | --- |
| Produto e limites | [docs/produto.md](docs/produto.md) |
| Arquitetura, log e segurança | [docs/arquitetura.md](docs/arquitetura.md) |
| Como desenvolver, branches e provas de PR | [docs/desenvolvimento.md](docs/desenvolvimento.md) |
| Decisões técnicas | [docs/decisoes/](docs/decisoes/) |
| Requisitos atuais | [openspec/specs/](openspec/specs/) |
| Mudanças em andamento | [openspec/changes/](openspec/changes/) |

## Licença

Nenhuma licença aberta foi concedida. O código está visível para consulta, mas
não há permissão geral de uso, cópia ou distribuição.
