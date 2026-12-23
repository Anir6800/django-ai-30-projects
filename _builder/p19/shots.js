const fs = require("fs"), path = require("path");
const TALK = "A bicycle is a good vehicle for short trips. A bicycle needs no petrol, so it does not make smoke. Riding a bicycle is also good exercise for the heart. Many students can reach college by bicycle in ten minutes. A bicycle needs simple care. The chain needs oil every month, and the tyres need air every week. Riders should wear a helmet and use lights in the evening.";
require("./kit.js")({
  app: "docs", e: "document", es: "documents", headline: "Read a long document",
  admin: ["/admin/docs/document/", "5 documents"], detailText: "semiconductor", listText: "One month without plastic",
  added: "Bicycles for students", badError: "at least 50 words",
  fill: async ({ page }) => {
    await page.fill("#id_title", "Bicycles for students");
    await page.selectOption("#id_category", { index: 1 });
    await page.fill("#id_text", TALK);
  },
  bad: async ({ page }) => { await page.fill("#id_text", "Too short"); },
  mobile: ["/summaries/", "/documents/upload/"],
  result: async ({ page, go, see }) => { await go("/summaries/"); await page.locator("td a").first().click(); await see("Keywords"); },
  steps: async (h) => {
    const { page, part, go, see, save, expect, dir } = h;
    const upload = async (file) => {
      await go("/documents/upload/"); await page.fill("#id_title", "Rainwater harvesting"); await page.selectOption("#id_category", { index: 1 });
      await page.setInputFiles("#id_file", file); await save();
    };
    const sum = async (id, length, count) => {
      await go(`/documents/${id}/`); await page.selectOption("#length", length); await page.click("text=Summarize");
      await see("% shorter"); expect(await page.locator("ul.mb-0 li").count() === count, `${count} sentences`);
    };
    const fake = path.join(dir, "fake.pdf"); fs.writeFileSync(fake, "only text");
    await upload(fake); await see("This file cannot be read"); fs.unlinkSync(fake);
    for (const e of ["txt", "docx", "pdf"]) { await upload(path.join(dir, "samples", `sample_document.${e}`)); await see("One millimetre of rain on one square metre"); }
    await see("Download the original file");
    const id = new URL(page.url()).pathname.match(/\d+/)[0];
    if (part >= 13) await sum(id, "short", 3);
    if (part >= 14) await see("Demo mode");
    if (part >= 15) { await sum(1, "long", 8); await sum(5, "short", 3); await sum(3, "medium", 5); await sum(id, "medium", 5); }
    if (part === 16) { await go("/summaries/?q=water"); await see("Water use in our college"); await go("/documents/?q=water&page=1"); await see("Rainwater harvesting"); }
    if (part === 17) { await go("/dashboard/"); await see("Shorter in total"); await page.waitForTimeout(1200); }
    if (part === 18) { await go("/api/summaries/"); await see("words_after"); await go("/api/documents/"); await see("HTTP 200 OK"); }
  },
});
