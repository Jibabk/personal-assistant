# Desenvolvimento

## Preparação

O projeto usa o [OpenSpec](https://github.com/Fission-AI/OpenSpec) 2.4.2, que
exige Node.js 22.20 ou mais recente.

```
npm install -g @fission-ai/openspec@2.4.2
openspec config set telemetry.enabled false
openspec validate --all --strict
```

O segundo comando desativa a coleta anônima de uso e é opcional.

As skills do OpenSpec em `.claude/skills/` são pastas reais, porque atalhos do
Git costumam falhar no Windows. O comando `openspec update` as troca por atalhos
para `.agents/`. Atualize o OpenSpec em um PR próprio e restaure as pastas.

A API usa o [uv](https://docs.astral.sh/uv/). Dentro de `api/`:

```
uv run python -m assistente
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

O primeiro comando também monta a tela quando o código dela muda. Os testes da
tela usam um navegador e a API de verdade. Dentro de `web/`:

```
npm ci
npx playwright install chromium
npm test
```

Cada cenário da especificação é ligado ao teste pelo nome exato: na API, com
`@pytest.mark.cenario("nome do cenário")`; na tela, no título do teste.

## Ciclo de uma mudança

| Passo | Skill | Resultado |
| --- | --- | --- |
| Explorar | `/openspec-explore` | Dúvidas resolvidas |
| Propor | `/openspec-propose` | Proposta, especificações, desenho e tarefas |
| Aprovar | | O mantenedor aprova antes de qualquer código |
| Aplicar | `/openspec-apply-change` | Uma tarefa por vez, com o teste antes do código |
| Provar | | PR com as provas abaixo |
| Revisar | | Uma sessão nova compara o código com a especificação |
| Integrar | | PR integrado quando cumpre as condições |
| Arquivar | `/openspec-archive-change` | Especificações atuais atualizadas |

## Fluxo de branches

`feat/...`, `fix/...`, `docs/...`, `test/...` ou `chore/...` → `dev` → `main` → `producao`

| Branch | Papel | Recebe de |
| --- | --- | --- |
| `dev` | Reunir mudanças prontas | Branches de desenvolvimento |
| `main` | Versão estável | Somente `dev` |
| `producao` | Versão em uso real | Somente `main` |

Cada passagem é um PR, sem pular etapas. Correções urgentes seguem o mesmo caminho.

## Provas de um PR

| Prova | O que mostrar |
| --- | --- |
| Rastreio | Cada cenário da especificação ligado ao seu teste |
| Caminho feliz | Teste aprovado e imagem da tela, quando houver |
| Caminho bloqueado | Tentativa inválida, mensagem recebida e confirmação de que nada foi gravado |
| Teste útil | O teste novo falhando antes da mudança e passando depois |
| Execução completa | Comandos e resultados |
| Log e segurança | Evento registrado e ausência de dados proibidos |
| Banco | Mudança de estrutura e caminho de volta, se houver |

São motivos de recusa: requisito sem cenário feliz e bloqueado, teste removido
ou enfraquecido, código sem mudança aprovada e alteração fora do escopo.

## Verificações no GitHub

Todo PR para `dev`, `main` ou `producao` roda estas verificações, definidas em
`.github/workflows/`:

| Verificação | Confere |
| --- | --- |
| API (Linux e Windows) | Estilo e testes da API |
| Tela (Linux e Windows) | Testes da tela com navegador |
| Especificações | OpenSpec e um teste para cada cenário |
| Fluxo de branches | Origem e destino do PR |
| Segredos | Chaves e senhas em todo o histórico |

A regra em `.github/regras-de-branch.json` faz as três branches só receberem
mudanças por PR, com tudo aprovado e sem conversa em aberto, inclusive de
administradores. O mantenedor a importa em Settings, Rules, Rulesets, na opção
"Import a ruleset". Alterar o arquivo não altera a regra já importada.

Os cenários de uma mudança em andamento só são cobrados quando todas as tarefas
dela estão prontas. Os das especificações atuais são cobrados sempre.

Para rodar as conferências na raiz do repositório:

```
uv run --project api python verificacao/cenarios.py
uv run --project api pytest verificacao
```

## Autonomia da IA

| Pode sozinha | Precisa perguntar | Nunca |
| --- | --- | --- |
| Editar código, rodar testes, criar branch, commit e push | Programar proposta não aprovada | Ler `.env` e chaves |
| Abrir PR; abrir e fechar issues com o motivo | Instalar dependência ou mudar o banco | Usar o banco de uso real |
| Integrar em `dev` e `main` com todas as condições cumpridas | Alterar testes obrigatórios, permissões ou regras de integração | Enviar direto para `dev`, `main` ou `producao` |
| | Integrar em `producao`, hospedar ou publicar | Integrar com falha, prova ausente ou verificação pendente |

**Condições para integrar:** fluxo de branches respeitado, mudança aprovada,
cenários com teste, verificações aprovadas na versão mais recente, provas no PR
e revisão por uma sessão nova sem problema em aberto.

A IA integra somente com o verificador, que confere essas condições no GitHub e
recusa se faltar alguma:

```
uv run --project api python verificacao/verificar_pr.py NUMERO --integrar
```

- Rode a partir de `dev` atualizada, para o PR não ser julgado por regras que ele
  mesmo alterou.
- A proposta citada no PR (mudança `nome`) precisa estar aprovada em `dev` antes do código.
- Uma alteração depois da revisão exige nova revisão.
- De `dev` para `main`, bastam o fluxo, as verificações e as provas, porque o
  conteúdo já foi conferido.
- Para `producao`, a IA acrescenta `--producao-confirmada-pelo-mantenedor` somente
  depois da confirmação.

Um hook do Claude Code, em `.claude/settings.json`, bloqueia o envio direto para as
três branches e a integração por outro comando. Ele evita enganos, mas um script
pode contorná-lo. O verificador também não prova quem escreveu a aprovação ou a
revisão, porque a IA e o mantenedor usam a mesma conta.

**Durante a fundação local**, o mantenedor aprovou as três primeiras integrações
e, em 27/12/2026, autorizou a IA a seguir integrando em `dev` sem parar a cada etapa.
PRs de outras pessoas sempre dependem do mantenedor.
