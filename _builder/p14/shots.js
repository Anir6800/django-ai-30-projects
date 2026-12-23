// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
require("./kit.js")(async ({ part, page, go, see, save, adminLogin, extraShot, mobile, common, expect }) => {
  const TEXT = "hey sir, i have finished my project. the the report is ready ,but i can't upload it. pls tell me what to do on monday";
  const addRow = async () => {
    await go("/drafts/add/");
    await page.fill("#id_title", "Project submission email"); await page.fill("#id_text", TEXT);
    if (part === 12) await see("25 words | 3 sentences");
    await save(); await see("Project submission email"); await page.waitForSelector("text=Back to drafts");
  };
  const rewrite = async (title) => {
    await go("/rewrite/"); const id = await page.locator("#id_draft option", { hasText: title }).first().getAttribute("value");
    await page.selectOption("#id_draft", id); await save(); await see("What changed?");
  };
  await common({ headline: "Write clear English in the right tone", list: "/drafts/", add: "/drafts/add/", addRow });
  if (part === 6) await adminLogin("/admin/writer/draft/", "6 drafts");
  if (part === 7) { expect(await go("/drafts/999/") === 404, "404"); await go("/drafts/"); expect(await page.locator("main .card").count() === 6, "6 cards"); }
  if (part === 8) { await addRow(); await go("/drafts/add/"); }
  if (part === 9) {
    await go("/drafts/1/edit/"); await page.fill("#id_text", "Too short"); await save(); await see("at least 3 words");
    await go("/drafts/2/delete/"); await save(); await see("Draft deleted.");
    await go("/drafts/1/edit/"); await save(); await see("Draft updated.");
  }
  if (part >= 12 && part !== 19) await addRow();
  if (part === 12) {
    await see("25 words | 3 sentences"); await go("/drafts/add/"); await page.fill("#id_title", "Project submission email"); await page.fill("#id_text", TEXT); await see("characters left");
  }
  if (part === 13 || part === 14) {
    await rewrite("Thank you note"); await see("Our rules found nothing to change.");
    await rewrite("Leave request to a teacher"); await see("Hello Madam, I cannot come to college on Monday because I have fever. I will submit the assignment on Tuesday. Thank you.");
    if (part === 14) await see("Demo mode");
    console.log("changes", await page.locator("main li").count());
  }
  if (part >= 15 && part !== 19) {
    const texts = {};
    for (const t of ["Hostel complaint", "Project report", "Internship email", "Leave request", "Thank you note", "Invitation", "Project submission"]) { await rewrite(t); texts[t] = await page.locator("#new-text").innerText(); }
    console.log(JSON.stringify(texts, null, 1)); await see("Demo mode");
  }
  if (part === 15) { await go("/history/"); await see("Hostel complaint"); await page.locator("td a").nth(5).click(); await see("New text"); }
  if (part === 16) { await go("/history/?tone=simple"); await see("Project report paragraph"); expect(await page.locator("td a").count() === 1, "one simple rewrite"); await go("/drafts/?page=2"); await see("page=1"); await go("/drafts/?q=notice"); await see("Hostel complaint"); }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("Changes per text"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/rewrites/"); await see("original"); await go("/api/drafts/"); await see("HTTP 200 OK"); }
  if (part === 20 && process.env.EXTRA) {
    await extraShot("dashboard"); await go("/history/"); await page.locator("td a").nth(5).click(); await see("What changed?"); await extraShot("result");
    await mobile(["/", "/drafts/", "/drafts/add/", "/rewrite/", "/dashboard/", "/history/"]);
    await go("/history/"); await page.locator("td a").first().click();
  }
});
