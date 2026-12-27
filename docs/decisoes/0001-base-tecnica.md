# 0001: Python na API e React nas telas

**Situação:** aceita em 27/12/2026.

**Decisão:** API em Python com FastAPI e telas em React com TypeScript.

**Motivo:** o mantenedor pode revisar as regras em Python, e as telas podem ser
aproveitadas em um aplicativo futuro.

**Consequência:** são duas linguagens. O cliente TypeScript será gerado a partir
da API, para evitar tipos duplicados.
