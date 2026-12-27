import { expect, test } from "@playwright/test";

import { API, API_COM_ERRO } from "../playwright.config";

test("Feliz: tudo inicia", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("status")).toHaveText("API conectada");
});

test("Feliz: erro localizável", async ({ page }) => {
  const espera = page.waitForResponse("**/estado");
  await page.goto(API_COM_ERRO);
  const { numero_do_pedido } = await (await espera).json();

  expect(numero_do_pedido).toBeTruthy();
  await expect(page.getByRole("status")).toContainText(numero_do_pedido);
});

test("a tela avisa quando a API não responde", async ({ page }) => {
  await page.route("**/estado", (rota) => rota.abort());
  await page.goto("/");
  await expect(page.getByRole("status")).toContainText("Sem conexão com a API");
});

test("Bloqueado: pedido de outro site", async ({ page }) => {
  await page.goto(API_COM_ERRO);
  for (const method of ["GET", "POST"]) {
    const espera = page.waitForResponse(`${API}/estado`);
    await page.evaluate(
      ([url, method]) => fetch(url, { method, mode: "no-cors" }).then(() => null),
      [`${API}/estado`, method],
    );
    expect((await espera).status()).toBe(403);
  }
});
