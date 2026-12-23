// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
const path = require("path");
require("./kit.js")(async ({ part, page, go, see, save, adminLogin, extraShot, mobile, common, expect }) => {
  const addRow = async () => {
    await go("/reviews/add/");
    await page.fill("#id_product", "StudyMate Chair"); await page.selectOption("#id_rating", "4");
    await page.fill("#id_text", "The seat is soft and the height is easy to change. One wheel makes a small noise.");
    await save(); await see("One wheel makes a small noise");
  };
  const check = async (text) => {
    await go("/reviews/?q=" + encodeURIComponent(text)); await page.click("text=Read more"); await page.click("text=Check this review");
    expect(await page.inputValue("#id_review") !== "", "review not chosen");
    await save(); await see("Why this score?");
  };
  await common({ headline: "Spot suspicious product reviews", list: "/reviews/", add: "/reviews/add/", addRow });
  if (part === 6) await adminLogin("/admin/reviews/review/", "10 reviews");
  if (part === 7) { expect(await go("/reviews/999/") === 404, "404"); await go("/reviews/"); await see("ZenBeat Earbuds"); }
  if (part === 8) { await addRow(); await go("/reviews/add/"); }
  if (part === 9) {
    await go("/reviews/1/edit/"); await page.fill("#id_text", "Bad"); await save(); await see("at least 10 characters");
    await go("/reviews/2/delete/"); await save(); await see("Review deleted.");
    await go("/reviews/1/edit/"); await save(); await see("Review updated.");
  }
  if (part >= 12 && part !== 19) {
    await go("/reviews/import/"); await page.setInputFiles("#id_file", path.join(process.env.PART_DIR, "samples/sample_reviews.csv"));
    await save(); await see("8 reviews imported.");
  }
  if (part === 13 || part === 14) { // newest first after 8 imported rows: sample 5 (lamp) is found by its text
    await go("/check/"); const label = await page.locator("#id_review option", { hasText: "#5" }).first().getAttribute("value");
    await page.selectOption("#id_review", label); await save(); await see("Copied text");
    if (part === 14) { await see("16 of 25"); await page.locator("text=How the score is made").scrollIntoViewIfNeeded(); }
    console.log("score", await page.locator(".fs-4").innerText());
  }
  if (part === 15) {
    for (const i of [5, 1, 8]) { await go(`/check/?review=${i}`); await save(); await see("Demo mode"); }
    await go("/history/"); await see("LumaDesk Lamp"); await page.locator("td a").last().click(); await see("Second opinion");
    await page.locator("text=Second opinion").scrollIntoViewIfNeeded();
  }
  if (part >= 16 && part !== 19) {
    for (const t of ["battery lasts", "with this product", "Boils one litre", "Worst zip", "recommended to everyone", "stopped heating", "Fake fake", "BEST EARBUDS"]) await check(t);
    console.log("score", await page.locator(".fs-4").innerText()); await see("Many suspicious signs"); await see("Demo mode");
  }
  if (part === 16) { await go("/history/?level=high"); await see("ZenBeat Earbuds"); await go("/reviews/?page=2"); await see("page=3"); await go("/reviews/?q=lamp"); await see("LumaDesk Lamp"); }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("Average score"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/checks/"); await see("opinion_source"); await go("/api/reviews/"); await see("HTTP 200 OK"); }
  if (part === 20 && process.env.EXTRA) {
    await extraShot("dashboard"); await go("/history/"); await page.locator("td a").first().click(); await see("Second opinion"); await extraShot("result");
    await mobile(["/", "/reviews/", "/check/", "/dashboard/", "/history/"]);
    await go("/history/"); await page.locator("td a").first().click();
  }
});
