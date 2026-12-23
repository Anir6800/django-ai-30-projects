// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
const path = require("path");
require("./kit.js")(async ({ part, page, go, see, save, adminLogin, extraShot, mobile, common, expect }) => {
  const PROGRAM = "name = 'Asha'\nfor number in range(3):\n    print(nmae, number)\n";
  const typeCode = async (text) => {
    if (part >= 12) await page.evaluate((t) => document.querySelector(".CodeMirror").CodeMirror.setValue(t), text);
    else await page.fill("#id_code", text);
  };
  const addRow = async () => {
    await go("/snippets/add/");
    await page.fill("#id_title", "Print my name"); await page.fill("#id_goal", "Print a name three times");
    await typeCode(PROGRAM); await save(); await see("Print a name three times");
  };
  const check = async (title) => { // newest first, so option text decides
    await go("/check/"); const id = await page.locator("#id_snippet option", { hasText: title }).first().getAttribute("value");
    await page.selectOption("#id_snippet", id); await save(); await see("Code health"); await page.waitForSelector(".CodeMirror");
  };
  const score = () => page.locator(".fs-4").innerText();
  await common({ headline: "Understand your Python code", list: "/snippets/", add: "/snippets/add/", addRow });
  if (part === 6) await adminLogin("/admin/codehelper/snippet/", "8 snippets");
  if (part === 7) {
    expect(await go("/snippets/999/") === 404, "404"); await go("/snippets/"); expect(await page.locator("main .card").count() === 8, "8 cards");
  }
  if (part === 8) { await addRow(); await go("/snippets/add/"); }
  if (part === 9) {
    await go("/snippets/1/edit/"); await page.fill("#id_code", "x"); await save(); await see("at least 5 characters");
    await go("/snippets/2/delete/"); await save(); await see("Snippet deleted.");
    await go("/snippets/1/edit/"); await save(); await see("Snippet updated.");
  }
  if (part >= 12 && part !== 19) {
    await go("/snippets/add/"); await page.fill("#id_title", "My even number program");
    await page.setInputFiles("#py-file", path.join(process.env.PART_DIR, "samples/even_number.py")); await page.waitForTimeout(300);
    await save(); await page.waitForSelector("text=Back to snippets"); await see("is_even"); await page.waitForSelector(".CodeMirror-linenumber"); expect(await page.locator(".CodeMirror-linenumber").count() > 5, "line numbers");
    if (part === 12) { await go("/snippets/add/"); await typeCode("x = 1\n".repeat(400)); await page.fill("#id_title", "Too long"); await save(); await see("300 lines");
      await go("/snippets/add/"); await page.fill("#id_title", "My even number program"); await page.setInputFiles("#py-file", path.join(process.env.PART_DIR, "samples/even_number.py")); await page.waitForTimeout(300); }
  }
  if (part === 13 || part === 14) {
    await check("Average of marks"); expect((await score()) === "100 / 100", "average of marks is clean"); await see("No common mistake was found");
    await check("missing colon"); await see("expected ':'");
    await check(part === 13 ? "Biggest number" : "typing mistake"); console.log("score", await score());
    await page.waitForSelector(".bad-line");
    if (part === 13) { await see("Code never runs"); await see("Python name reused"); }
    if (part === 14) { await see("Demo mode"); await see("Did you mean total?"); await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight)); }
  }
  if (part >= 15 && part !== 19) {
    for (const t of ["missing colon", "never stops", "Safe division", "Biggest number", "unused names", "Shopping list", "even number", "Average of marks", "typing mistake"]) { await check(t); console.log(t, await score()); }
    await see("Demo mode"); await see("Did you mean total?");
  }
  if (part === 15) { await go("/history/"); await see("Safe division"); }
  if (part === 16) { await go("/history/?level=high"); await see("Average of marks"); await go("/snippets/?page=2"); await see("page=3"); await go("/snippets/?q=bill"); await see("Bill with a typing mistake"); }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("Average health"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/reports/"); await see("explanation"); await go("/api/snippets/"); await see("HTTP 200 OK"); }
  if (part === 20 && process.env.EXTRA) {
    await extraShot("dashboard"); await go("/history/"); await page.locator("td a").first().click(); await page.waitForSelector(".bad-line"); await extraShot("result");
    await mobile(["/", "/snippets/", "/snippets/add/", "/check/", "/dashboard/", "/history/"]);
    await page.setViewportSize({ width: 390, height: 800 }); await go("/history/"); await page.locator("td a").first().click(); await page.waitForTimeout(300);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= 391), "report is too wide on mobile");
    await page.setViewportSize({ width: 1200, height: 700 }); await go("/history/"); await page.locator("td a").first().click(); await page.waitForSelector(".bad-line");
  }
});
