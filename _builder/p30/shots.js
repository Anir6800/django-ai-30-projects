const fs = require("fs"), path = require("path");
const TALK = "The town school opened a new computer room on Tuesday. The room has 25 computers and one printer. The school office said that the room cost six lakh rupees. Students can use the room from 10 in the morning to 4 in the afternoon. A teacher will help beginners in the first month. Parents visited the room on the opening day and asked about safety rules.";
require("./kit.js")({
  app: "news", e: "article", es: "articles", headline: "See how a news story",
  admin: ["/admin/news/article/", "6 articles"], detailText: "railway station", listText: "Miracle drink",
  added: "School opens a computer room", badError: "at least 50 words",
  fill: async ({ page }) => {
    await page.fill("#id_title", "School opens a computer room"); await page.fill("#id_source_name", "Sample School Letter (made-up)");
    await page.selectOption("#id_category", { index: 1 }); await page.fill("#id_text", TALK);
  },
  bad: async ({ page }) => { await page.fill("#id_text", "Too short"); },
  mobile: ["/reports/", "/articles/import/", "/reports/1/"],
  result: async ({ page, go, see }) => { await go("/reports/?q=shocking"); await page.locator("td a").first().click(); await see("not truth"); },
  steps: async (h) => {
    const { page, part, go, see, save, expect, dir } = h;
    const load = async (text) => { await go("/articles/import/"); await page.selectOption("#id_category", { index: 2 }); await page.fill("#id_feed", text); await save(); };
    const check = async (id, level) => { await go(`/articles/${id}/`); await page.click("text=Check this story"); await see("not truth"); await see(level); };
    await load("hello"); await see("This is not correct XML");
    const feed = fs.readFileSync(path.join(dir, "samples/sample_feed.xml"), "utf8");
    await load(feed); await see("New stories added: 3."); if (part === 12) return;
    await check(1, "Few signs"); await check(2, "Many signs"); await see("Why are these words marked?");
    if (part >= 14) await see("Demo mode");
    if (part >= 15) { await check(4, "Some signs"); await check(3, "Few signs"); await check(6, "Many signs"); await check(5, "signs"); }
    if (part === 15) await go("/reports/");
    if (part === 16) { await go("/reports/?q=bus"); await see("New bus lane"); await go("/articles/?q=bus"); await see("Shocking bus lane"); }
    if (part === 17) { await go("/dashboard/"); await see("Average signs"); await page.waitForTimeout(1200); }
    if (part === 18) { await go("/api/articles/"); await see("HTTP 200 OK"); await go("/api/reports/"); await see("not truth"); }
  },
});
