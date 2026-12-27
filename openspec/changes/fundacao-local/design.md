## Context

O repositório está vazio. O sistema roda só no computador do usuário e será
desenvolvido pela IA e pelo mantenedor, que usa Windows.

## Goals / Non-Goals

**Goals:** base executável, protegida e verificável, com o mínimo de peças.

**Non-Goals:** funcionalidades de estudo, banco, IA, login e hospedagem.

## Decisions

- **Pastas:** `api/` para Python e `web/` para React.
- **Ferramentas:** uv, pytest e ruff na API; Vite, Vitest e Playwright nas telas.
- **Uma só porta:** a API entrega a tela já montada. O comando de início monta a
  tela quando o código dela muda.
- **Adiados para a mudança 2:** Vitest e o cliente TypeScript gerado, porque a tela
  ainda faz uma única consulta.
- **Acesso:** a API usa somente o endereço `127.0.0.1`.
- **Log:** arquivo JSON fora do repositório, por 14 dias.
- **Cenário com teste:** cada teste cita o nome do cenário, e um script compara as duas listas.
- **Integração:** um script único confere as condições. O GitHub barra a integração
  com falha, e um hook local impede o uso de outro comando.
- **Windows:** comandos e scripts precisam funcionar no Windows e no Linux.

## Risks / Trade-offs

- A IA e o mantenedor usam a mesma conta do GitHub. O verificador confere que há
  aprovação registrada, mas não prova quem a escreveu.
- O hook local não vale para integrações feitas pelo site. Por isso, as regras
  essenciais também ficam na proteção de branch.
- Até a tarefa 4.2, as verificações estão incompletas. O mantenedor autorizou integrar em `dev` mesmo assim.

## Migration Plan

Não há dados nem versão anterior. Desfazer significa reverter o PR correspondente.
