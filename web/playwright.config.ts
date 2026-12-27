import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

import { defineConfig } from "@playwright/test";

export const API = "http://127.0.0.1:8123";
export const API_COM_ERRO = "http://127.0.0.1:8124";

// Mantém o log dos testes longe do log de uso real.
const env = { LOCALAPPDATA: mkdtempSync(join(tmpdir(), "assistente-")) };

export default defineConfig({
  testDir: "e2e",
  forbidOnly: true,
  use: { baseURL: API },
  webServer: [
    {
      command: "uv run python -m assistente --porta 8123 --sem-navegador",
      cwd: "../api",
      url: API,
      timeout: 120_000,
      env,
    },
    {
      command: "uv run python -m tests.api_com_erro",
      cwd: "../api",
      port: 8124,
      env,
    },
  ],
});
