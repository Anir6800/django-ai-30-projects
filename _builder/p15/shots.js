// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
require("./kit.js")(async ({ part, page, go, see, hidden, save, press, follow, check, signup, login, logout, admin, expect, shot, mobile, url }) => {
  const day = (ago) => new Date(Date.now() - ago * 86400000).toISOString().slice(0, 10);
  const write = async (ago, mood, feelings, text) => {
    await go("/entries/add/");
    await page.fill("#id_date", day(ago)); await check("mood", mood); await check("feelings", ...feelings);
    await page.fill("#id_text", text); await save(); await see(text.slice(0, 20)); return url();
  };
  const HEAVY = "Invented test entry: I don't want to live like this any more.";
  const DAYS = [
    [12, "Good", ["Thankful"], "Long walk by the lake with friends."], [10, "Low", ["Worried"], "Exam notes all evening and very little sleep."],
    [8, "Very good", ["Happy"], "Cricket with friends, then music."], [6, "Low", ["Tired"], "Another exam. Studied alone until late."],
    [4, "Okay", ["Calm"], "Quiet Sunday with music and tea."], [2, "Good", ["Proud"], "Finished my project and went for a walk."],
  ];
  const footer = () => see("14416");

  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await footer(); await go("/"); await see("A quiet place for your thoughts"); }
  if (part === 6) { await admin("/admin/journal/activity/"); await see("10 activities"); await go("/admin/journal/entry/"); await see("8 entries"); await go("/admin/journal/activity/"); }
  if (part === 7) { expect(await go("/entries/999/") === 404, "404"); await go("/entries/1/"); await see("Slept well"); await go("/entries/"); await see("Cricket with friends"); await footer(); }
  if (part === 8) { await write(0, "Good", ["Calm"], "A nice slow morning with tea."); await go("/help/"); await see("Tele-MANAS"); await go("/entries/add/"); await hidden("---------"); }
  if (part === 9) {
    await go("/entries/1/edit/"); await page.fill("#id_date", day(-3)); await save(); await see("in the future");
    await go("/entries/2/delete/"); await save(); await see("Entry deleted.");
    await go("/entries/1/edit/"); await save(); await see("Entry updated.");
  }
  if (part === 10) {
    await go("/entries/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login");
    await signup("asha"); await logout(); await login("asha"); await write(0, "Good", ["Calm"], "A nice slow morning with tea."); await go("/entries/");
  }
  if (part === 11) {
    await go("/entries/"); await see("invented sample entries");
    await signup("asha"); const mine = await write(0, "Good", ["Calm"], "A nice slow morning with tea.");
    await logout(); await signup("ravi"); expect(await go(mine) === 404, "private entry is visible"); await go("/entries/"); await hidden("slow morning");
    await logout(); await login("asha"); await go("/entries/"); await see("slow morning"); await hidden("Slept well");
  }
  if (part === 12) {
    await signup("asha"); await write(0, "Good", ["Calm"], "A nice slow morning with tea.");
    await go("/privacy/"); await page.fill("#id_pin", "12ab"); await page.fill("#id_again", "12ab"); await save(); await see("Use 4 to 8 numbers.");
    await page.fill("#id_pin", "2580"); await page.fill("#id_again", "2580"); await save(); await see("Your PIN is set.");
    await press("Lock now"); await see("Your journal is locked"); await go("/entries/"); await see("Your journal is locked"); await hidden("slow morning");
    await page.fill("#id_pin", "0000"); await save(); await see("This PIN is not correct.");
    await page.fill("#id_pin", "2580"); await save(); await see("slow morning"); await go("/privacy/");
  }
  if (part >= 13 && part !== 19) {
    await signup("asha"); for (const d of DAYS) await write(...d);
    await go("/patterns/"); await see("friends"); await see("exam");
    // Heavy words: help contacts first, no activities and no AI.
    const heavy = await write(0, "Very low", ["Sad"], HEAVY);
    await see("You do not have to carry this alone"); await hidden("Something small you could do"); await hidden("Kind reflection");
    if (part >= 14) { await go(heavy + "reflect/"); expect(url() === heavy, "heavy entry reached the reflection page"); await see("You do not have to carry this alone"); }
    await go(heavy + "delete/"); await save(); await see("Entry deleted.");
    const entry = await write(1, "Good", ["Calm", "Thankful"], "Breakfast with my family and a slow walk. I want to remember this morning."); await see("Something small you could do");
    if (part >= 14) { await follow("Kind reflection"); await see("nothing is sent anywhere"); await press("Show a reflection"); await see("Demo mode"); }
    if (part === 13) await go("/patterns/");
    if (part === 15) {
      await go("/privacy/"); const [file] = await Promise.all([page.waitForEvent("download"), page.click("text=Download my journal")]);
      const data = JSON.parse(require("fs").readFileSync(await file.path(), "utf8")); expect(data.entries.length === 7, `export has ${data.entries.length} entries`); await go(entry);
    }
    if (part === 16) { await go("/entries/?mood=4&start=" + day(30)); await see("family"); await hidden("Quiet Sunday"); await go("/entries/?start=bad"); await see("Enter a valid date"); await go("/entries/"); await see("page=2"); await go("/entries/?q=friends&mood=&start=&end="); await see("Cricket"); await hidden("Quiet Sunday"); }
    if (part === 17 || part === 20) { await go("/dashboard/"); await see("There is no target here"); await page.waitForTimeout(1200); }
    if (part === 18) { await go("/api/activities/"); await see("Slow breathing"); await go("/api/entries/"); await see("needs_help"); await see("HTTP 200 OK"); }
    if (part === 20) {
      await shot("dashboard"); await go("/patterns/"); await shot("result");
      await mobile(["/", "/entries/", entry, "/entries/add/", "/patterns/", "/privacy/", "/dashboard/", "/help/"]);
      await go("/delete-all/"); await page.fill("#id_password", "wrong-password"); await save(); await see("not correct");
      await go("/patterns/");
    }
  }
});
