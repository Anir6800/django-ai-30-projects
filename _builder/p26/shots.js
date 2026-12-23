// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
require("./kit.js")(async ({ part, page, go, see, hidden, save, press, follow, check, signup, login, logout, admin, expect, shot, mobile, url }) => {
  const addSkill = async () => {
    await go("/skills/add/");
    await page.fill("#id_name", "Juggling"); await page.selectOption("#id_category", "sport");
    await page.fill("#id_description", "Keep three balls in the air and learn two tricks.");
    await page.fill("#id_first_session", "Throw and catch one ball with both hands");
    await save(); await see("Juggling"); return url();
  };
  const profile = async (name, teaches, learns) => {
    await go("/profile/edit/");
    await page.fill("#id_name", name); await page.fill("#id_about", "I like to learn new things.");
    await check("teaches", ...teaches); await check("learns", ...learns);
    await check("free_times", "Weekday evenings", "Weekend mornings"); await page.check("#id_is_open");
  };

  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("Teach one skill, learn another"); }
  if (part === 6) { await admin("/admin/exchange/skill/"); await see("16 skills"); }
  if (part === 7) { expect(await go("/skills/999/") === 404, "404"); await go("/skills/1/"); await see("First session"); await go("/skills/"); await see("Guitar"); }
  if (part === 8) { await addSkill(); await go("/skills/add/"); }
  if (part === 9) {
    await go("/skills/add/"); await page.fill("#id_name", "guitar"); await page.selectOption("#id_category", "art");
    await page.fill("#id_description", "Learn to play simple songs."); await save(); await see("already in the list");
    await go("/skills/2/delete/"); await save(); await see("Skill deleted.");
    await go("/skills/1/edit/"); await save(); await see("Skill updated.");
  }
  if (part === 10) {
    await go("/skills/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login");
    await signup("asha"); await logout(); await login("asha"); await addSkill(); await go("/skills/");
  }
  if (part === 11) {
    await signup("asha"); const mine = await addSkill();
    await logout(); await signup("ravi"); expect(await go(mine) === 404, "unapproved skill is visible"); await go("/");
    await logout(); await login("asha"); await go("/skills/"); await see("Waiting for approval");
  }
  if (part >= 12 && part !== 19) {
    await signup("asha");
    if (part === 12) { await profile("Asha Sample", ["Guitar"], ["Guitar"]); await save(); await see("cannot teach and learn the same"); }
    await profile("Asha Sample", part === 12 ? ["Guitar", "Python Programming", "Excel"] : ["Python Programming", "Excel"], part === 12 ? ["Photography"] : ["Guitar", "Photography"]);
    await save(); await see("Profile saved."); await see("Other students can find you");
  }
  if (part >= 13 && part !== 19) {
    await go("/matches/"); await see("Two-way swap"); await see("One way only");
    console.log(`part ${part}`, await page.locator(".badge-score").allInnerTexts());
    if (part === 14) { await follow("Write a request"); await press("Suggest a message"); await see("Demo mode"); }
    if (part >= 15) {
      const send = async (n) => { await go("/matches/"); await page.locator("text=Write a request").nth(n).click(); await press("Suggest a message"); await see("Demo mode"); await press("Send request"); await see("Request sent"); return url(); };
      // A second student with a real login accepts the request and answers.
      await logout(); await signup("ravi"); await profile("Ravi Sample", ["Guitar", "Photography"], ["Python Programming"]); await save();
      await logout(); await login("asha"); await send(1); const chat = await send(0); await see("Ravi Sample"); await see("The chat opens when");
      await logout(); await login("ravi"); await go("/requests/"); await go(chat); await press("Accept and chat"); await see("Request accepted.");
      await page.fill("#id_text", "Hi Asha! Yes, Saturday morning is good for me."); await press("Send"); await see("Saturday morning is good");
      await logout(); await login("asha"); await go(chat);
      await page.fill("#id_text", "Great! I will bring my laptop, please bring your guitar."); await press("Send"); await see("bring my laptop");
      if (part === 16) {
        // Ravi writes in a second browser. Asha's page must show it without a refresh.
        const other = await (await page.context().browser().newContext()).newPage(); const base = new URL(page.url()).origin;
        await other.goto(base + "/accounts/login/"); await other.fill("#id_username", "ravi"); await other.fill("#id_password", "learn-django-42");
        await other.click("main button[type=submit]"); await other.goto(base + chat);
        await other.fill("#id_text", "See you at the library at 10. <b>Bye!</b>"); await other.locator("main button", { hasText: "Send" }).click();
        await page.waitForFunction(() => document.getElementById("chat").innerText.includes("<b>Bye!</b>"), null, { timeout: 15000 });
        await go("/skills/?q=basics&page=1"); await see("Kathak Basics"); await hidden("Badminton"); await go("/requests/?status=accepted"); await see("Ravi Sample");
        await go("/skills/"); await see("page=2"); await go(chat);
      }
      if (part === 17 || part === 20) { await go("/dashboard/"); await see("Active exchanges"); await page.waitForTimeout(1200); }
      if (part === 18) { await go("/api/matches/"); await see("they_teach"); await go("/api/requests/"); await see("score"); await go("/api/skills/"); await see("HTTP 200 OK"); }
      if (part === 20) {
        await shot("dashboard"); await go(chat); await shot("chat");
        await mobile(["/", "/skills/", "/matches/", "/profile/", "/requests/", chat, "/dashboard/"]);
        await go("/matches/"); await shot("result");
      }
    }
  }
});
