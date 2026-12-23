// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
require("./kit.js")(async ({ part, page, go, see, hidden, save, press, follow, check, signup, login, logout, admin, expect, shot, mobile, url }) => {
  const addIdea = async (title = "Lost and Found Board", skills = ["Python", "Django", "SQL", "UI Design", "Testing"]) => {
    await go("/ideas/add/");
    await page.fill("#id_title", title);
    await page.selectOption("#id_topic", "web");
    await page.fill("#id_summary", "A college website where students post lost and found things with a photo.");
    await check("skills", ...skills);
    await save(); await see(title); return url();
  };
  const profile = async (name, skills, contact) => {
    await go("/profile/edit/");
    await page.fill("#id_name", name); await page.fill("#id_course", "Second year, IT");
    await check("skills", ...skills); await check("interests", "Web", "Education"); await check("free_days", "Saturday", "Sunday");
    await page.fill("#id_contact", contact); await page.check("#id_is_open");
    await save(); await see("Profile saved."); await see("Your profile can be found");
  };

  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("right team for your project idea"); }
  if (part === 6) { await admin("/admin/teams/projectidea/"); await see("6 project ideas"); await go("/admin/teams/skill/"); await see("24 skills"); }
  if (part === 7) { expect(await go("/ideas/999/") === 404, "404"); await go("/ideas/1/"); await see("Django"); await go("/ideas/"); await see("Library Seat Tracker"); }
  if (part === 8) { await addIdea(); await go("/ideas/add/"); }
  if (part === 9) {
    await go("/ideas/1/edit/"); await page.fill("#id_summary", "Too short"); await save(); await see("at least 40 characters");
    await go("/ideas/2/delete/"); await save(); await see("Idea deleted.");
    await go("/ideas/1/edit/"); await save(); await see("Idea updated.");
  }
  if (part === 10) {
    await go("/ideas/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login");
    await signup("asha"); await logout(); await login("asha"); await addIdea(); await go("/ideas/");
  }
  if (part === 11) {
    await signup("asha"); const mine = await addIdea(); await see("UI Design");
    await logout(); await signup("ravi"); expect(await go(mine) === 404, "private idea is visible"); await go("/");
    await logout(); await login("asha"); await go("/ideas/");
  }
  if (part >= 12 && part !== 19) { await signup("asha"); await profile("Asha Sample", ["Python", "Writing"], "asha@example.com"); }
  if (part >= 13 && part !== 19) {
    const idea = await addIdea(); await follow("Find teammates");
    await see("Suggested small team"); await see("% match"); await hidden("90000 0000");
    console.log(`part ${part}`, await page.locator(".team-box").innerText(), await page.locator(".badge-score").allInnerTexts());
    if (part === 14) { await follow("Write an invite"); await press("Suggest a message"); await see("Demo mode"); }
    if (part >= 15) {
      const invite = async (n) => { await go(idea + "matches/"); await page.locator("text=Write an invite").nth(n).click(); await press("Suggest a message"); await see("Demo mode"); await press("Send invite"); await see("Invite sent"); };
      // A second student with a real login accepts an invite.
      await logout(); await signup("ravi"); await profile("Ravi Sample", ["Django", "SQL", "Testing"], "ravi@example.com");
      await logout(); await login("asha"); await invite(0); await see("Ravi Sample"); await hidden("ravi@example.com");
      await invite(0); await invite(0);
      await logout(); await login("ravi"); await go("/invites/"); await hidden("asha@example.com"); await press("Accept"); await see("asha@example.com");
      await logout(); await login("asha"); await go("/invites/"); await see("ravi@example.com");
      if (part === 15) await go("/invites/");
      if (part === 16) { await go("/invites/?status=accepted"); await see("Ravi Sample"); await go("/ideas/?q=design&page=1"); await see("Library Seat Tracker"); await hidden("Bus Delay"); }
      if (part === 17 || part === 20) { await addIdea("Class Quiz Night", ["React", "SQL", "Planning", "Charts"]); await go("/dashboard/"); await see("Teammates"); await page.waitForTimeout(1200); }
      if (part === 18) { await go("/api" + idea + "matches/"); await see("covers"); await hidden("90000"); await go("/api/invites/"); await see("score"); await go("/api/ideas/"); await see("HTTP 200 OK"); }
      if (part === 20) {
        await shot("dashboard");
        await mobile(["/", "/ideas/", idea + "matches/", "/profile/", "/invites/", "/dashboard/"]);
        await addIdea(); await follow("Find teammates"); await shot("result");
      }
    }
  }
});
