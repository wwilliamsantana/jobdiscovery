import assert from "node:assert/strict";
import { chromium } from "playwright-core";

const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
try {
  const page = await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  await page.goto(process.env.PANEL_URL || "http://127.0.0.1:3000");
  await page.locator(".job").first().tap();
  await page.getByRole("link",{name:"Preparar currículo"}).tap();
  await page.getByLabel("Resumo profissional",{exact:true}).fill("Texto sintético para verificar a prévia.");
  const preview=page.getByRole("region",{name:"Prévia do currículo"});
  await preview.getByText("Texto sintético para verificar a prévia.").waitFor();
  assert.ok(await page.getByRole("button",{name:"Salvar versão"}).isEnabled());
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth));
  await page.emulateMedia({media:"print"});
  assert.equal(await page.getByLabel("Editar currículo").isVisible(), false);
  const pdf=await page.pdf({format:"A4"});
  assert.equal(pdf.subarray(0,5).toString(),"%PDF-");
  console.log("Editor, prévia e impressão validados.");
} finally {await browser.close();}
