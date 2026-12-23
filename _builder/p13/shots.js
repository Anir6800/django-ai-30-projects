// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
const path = require("path");
require("./kit.js")(async ({ part, page, go, see, save, adminLogin, extraShot, mobile, common, expect }) => {
  const addRow = async () => {
    await go("/expenses/add/");
    await page.fill("#id_note", "Train ticket"); await page.selectOption("#id_category", "travel"); await page.fill("#id_amount", "185.50"); await page.fill("#id_date", "2026-11-30");
    await save(); await page.waitForSelector("text=Back to expenses"); await see("Train ticket"); await see("185.50");
  };
  const csv = require("fs").readFileSync(path.join(__dirname, "part12.py"), "utf8").match(/CSV = '''\n([\s\S]*?)'''/)[1];
  const importCsv = async (text, message) => {
    await go("/import/"); await page.setInputFiles("#id_file", { name: "expenses.csv", mimeType: "text/csv", buffer: Buffer.from(text) });
    await save(); await page.waitForSelector("text=" + message);
  };
  const budgets = async (list) => { await go("/budgets/"); for (const [c, a] of Object.entries(list)) await page.fill("#id_" + c, a); await save(); await page.waitForSelector("text=Budgets saved."); };
  const month = async (value) => { await go("/insights/"); await page.selectOption("#id_month", value); await save(); await page.waitForSelector("text=Each category"); };
  await common({ headline: "Know where your money goes", list: "/expenses/", add: "/expenses/add/", addRow });
  if (part === 6) await adminLogin("/admin/expenses/expense/", "8 expenses");
  if (part === 7) { expect(await go("/expenses/999/") === 404, "404"); await go("/expenses/"); expect(await page.locator("main .card").count() === 8, "8 cards"); }
  if (part === 8) { await addRow(); await go("/expenses/add/"); }
  if (part === 9) {
    await go("/expenses/1/edit/"); await page.fill("#id_amount", "0"); await save(); await page.waitForSelector("text=Please enter 0.01");
    await go("/expenses/2/delete/"); await save(); await page.waitForSelector("text=Expense deleted.");
    await go("/expenses/1/edit/"); expect(await page.inputValue("#id_date") === "2026-11-01", "date is filled"); await save(); await page.waitForSelector("text=Expense updated.");
  }
  if (part >= 12 && part !== 19) {
    await importCsv(csv, "34 new expenses, 0 already saved.");
    if (part === 12) { await importCsv(csv, "0 new expenses, 34 already saved."); await importCsv(csv + "31/31/2026,food,Tea,20\n2026-11-30,fun,Quiz entry,50\n", "Line 36: the date is not correct"); await see("1 new expenses, 34 already saved."); }
  }
  if (part >= 13 && part !== 19) {
    await month("2026-08"); await see("There is no month before to compare.");
    await budgets({ food: "2500", shopping: "1000", travel: "600", study: "500", fun: "400" });
    await month("2026-11"); await see("+41%"); await see("Unusual: Winter jacket"); await see("Over budget"); await see("11,639");
    expect(await page.locator(".alert-warning").count() === 1, "one unusual expense");
  }
  if (part >= 14 && part !== 19) {
    await page.locator("main form[method=post] button").click(); await page.waitForSelector("text=Demo mode"); await see("over your budget"); console.log(await page.locator(".keep-lines").innerText());
  }
  if (part >= 15 && part !== 19) { for (const m of ["2026-09", "2026-10", "2026-11"]) { await month(m); await page.locator("main form[method=post] button").click(); await page.waitForSelector("text=Demo mode"); console.log(await page.locator(".keep-lines").innerText()); } }
  if (part === 15) { await go("/history/"); await see("October 2026"); await page.locator("td a").first().click(); await page.waitForSelector("text=Saving tips"); }
  if (part === 16) {
    await go("/history/?budget=ok"); const n = await page.locator("td a").count(); console.log("ok reports", n); expect(n === 2, "two reports in budget"); await go("/expenses/?page=2"); await see("page=4"); await see("page=1");
    await go("/expenses/?q=bus"); expect(await page.locator("main .card").count() === 4, "4 bus passes"); await go("/expenses/");
  }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("Average month"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/reports/"); await see("over_budget"); await go("/api/expenses/"); await see("HTTP 200 OK"); }
  if (part === 20 && process.env.EXTRA) {
    await extraShot("dashboard"); await go("/history/"); await page.locator("td a").first().click(); await page.waitForSelector("text=Saving tips"); await extraShot("result");
    await mobile(["/", "/expenses/", "/expenses/add/", "/import/", "/insights/?month=2026-11", "/budgets/", "/dashboard/", "/history/", "/history/1/"]);
    await go("/history/"); await page.locator("td a").first().click(); await page.waitForSelector("text=Saving tips");
  }
});
