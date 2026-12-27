# personal-assistant
Assistente de estudos local: API em Python (`api/`) e telas em React (`web/`).

# Onde encontrar
- Produto e limites: docs/produto.md
- Arquitetura, log e segurança: docs/arquitetura.md
- Branches, provas de PR e autonomia da IA: docs/desenvolvimento.md
- Decisões técnicas: docs/decisoes/
- Requisitos atuais: openspec/specs/
- Mudanças em andamento: openspec/changes/

# Método
- Nenhum código sem mudança aprovada em openspec/changes/.
- Uma tarefa por vez; o teste vem antes do código.
- Todo PR prova o caminho feliz e o que deve ser bloqueado.
- Branches: feat/, fix/ etc. -> dev -> main -> producao, sempre por PR.
- Integrar só com verificacao/verificar_pr.py. Em producao, só com confirmação
  do mantenedor.

# Comandos
- Especificações: openspec validate --all --strict
- Iniciar tudo (dentro de `api/`): uv run python -m assistente
- Testes da API: uv run pytest
- Testes da tela (dentro de `web/`): npm test
- Estilo da API: uv run ruff check . && uv run ruff format --check .

# Regras gerais
- Perguntar antes de adicionar dependência ou mudar a estrutura do banco.
- Repositório público: nunca colocar segredos ou dados pessoais em código,
  teste, log, issue ou PR. Usar dados fictícios.
- Escrever documentos, interface e commits em português do Brasil.
- Este arquivo só contém o que vale para o projeto inteiro. Requisitos e
  detalhes de implementação ficam nos locais acima.
