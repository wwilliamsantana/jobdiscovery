import assert from "node:assert/strict";
import { chromium } from "playwright-core";

const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
try {
  for (const width of [320, 390]) {
    const page = await browser.newPage({ viewport: { width, height: 844 }, isMobile: true, hasTouch: true });
    await page.goto(process.env.PANEL_URL || "http://127.0.0.1:3000");
    const jobs = page.locator(".job");
    await jobs.first().waitFor();
    const total = await jobs.count();
    const title = await jobs.first().locator("span > b").innerText();
    const query = page.getByRole("searchbox");
    await query.fill("xyz-inexistente-291847");
    await page.getByText("Nenhuma vaga encontrada.").waitFor();
    await query.fill(title);
    await jobs.first().waitFor();
    assert.equal(await jobs.first().locator("span > b").innerText(), title);
    await page.getByRole("button", { name: "Filtros", exact: true }).tap();
    await query.fill("");
    const catalog = [];
    let offset = 0;
    while(offset !== null) {
      const response = await fetch("http://127.0.0.1:8000/api/v1/jobs?limit=100&offset="+offset, {headers:{"x-job-discovery":"local"}});
      assert.ok(response.ok);
      const data = await response.json();
      catalog.push(...data.items);
      offset = data.next;
    }
    await page.getByLabel("Senioridade").selectOption("entry");
    await page.getByLabel("Fonte", {exact:true}).selectOption({index:1});
    const expected = catalog.filter(job=>!job.hidden && ["intern","trainee","junior"].includes(job.level) && job.origins.some(origin=>origin.source==="greenhouse"));
    assert.equal(await jobs.count(), expected.length);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth), true);
    await page.getByText("Limpar filtros").tap();
    await page.getByRole("button", { name: "Fechar" }).tap();
    assert.equal(await jobs.count(), total);
    await jobs.first().tap();
    const detail = page.getByRole("article", {name:"Detalhes da vaga"});
    await detail.waitFor();
    assert.equal(await detail.locator("h2").innerText(), title);
    assert.match(await detail.getByText("Ver vaga original").getAttribute("href"), /^https:\/\//);
    await detail.getByText("Sobre a vaga").scrollIntoViewIfNeeded();
    await detail.getByText("Voltar às vagas").tap();
    await detail.waitFor({ state:"hidden" });
    assert.equal(await jobs.first().evaluate(el=>el===document.activeElement),true);
    console.log(width, total, title);
    await page.close();
  }
} finally { await browser.close(); }
