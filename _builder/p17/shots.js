// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
require("./kit.js")(async ({ part, page, go, see, hidden, save, press, follow, check, signup, login, logout, admin, expect, shot, mobile, url }) => {
  const add = async (minutes = "4") => {
    await go("/exercises/add/");
    await page.fill("#id_name", "Towel Row"); await page.selectOption("#id_muscle", "upper"); await page.fill("#id_minutes", minutes);
    await check("avoid_for", "Shoulder"); await page.fill("#id_how_to", "Hold a towel with both hands and pull it apart slowly.");
    await save(); if (minutes === "4") { await see("Towel Row"); return url(); }
  };
  const profile = async (days, minutes, sore, ready = true) => {
    await go("/profile/edit/");
    await page.fill("#id_days", days); await page.fill("#id_minutes", minutes);
    await page.check("#id_equipment_0"); for (const n of sore) await page.check(`#id_limits_${n}`);
    if (ready) await page.check("#id_is_ready");
    await page.evaluate(() => document.querySelector("main form").noValidate = true);
    await save();
  };
  const note = () => see("Stop if you feel pain");

  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await note(); await go("/"); await see("Move a little, in a way that suits you"); }
  if (part === 6) { await admin("/admin/fitness/exercise/"); await see("32 exercises"); }
  if (part === 7) { expect(await go("/exercises/999/") === 404, "404"); await go("/exercises/1/"); await see("Leave it out if this is sore"); await go("/exercises/"); await see("Wall Push-up"); await note(); }
  if (part === 8) { await add(); await go("/exercises/add/"); }
  if (part === 9) {
    await add("60"); await see("Use 1 to 10 minutes");
    await go("/exercises/2/delete/"); await save(); await see("Exercise deleted.");
    await go("/exercises/1/edit/"); await save(); await see("Exercise updated.");
  }
  if (part === 10) {
    await go("/exercises/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login");
    await signup("asha"); await logout(); await login("asha"); await add(); await go("/exercises/");
  }
  if (part === 11) {
    await signup("asha"); const mine = await add();
    await logout(); await signup("ravi"); expect(await go(mine) === 404, "private exercise is visible"); expect(await go("/exercises/1/edit/") === 404, "sample can be edited"); await go("/");
    await logout(); await login("asha"); await go(mine); await see("Edit"); await go("/exercises/"); await see("Mine"); await page.locator("text=Towel Row").scrollIntoViewIfNeeded();
  }
  if (part >= 12 && part !== 19) {
    await signup("asha");
    if (part === 12) {
      await profile("7", "90", [], true); await see("less than or equal to 6"); await see("less than or equal to 45");
      await profile("3", "20", [], false); await see("Please talk to a doctor first");
    }
    await profile("3", "20", [0]); await see("Profile saved."); await see("Knee");
  }
  if (part >= 13 && part !== 19) {
    await go("/planner/"); await see("exercises fit your level"); await see("Rest day"); await see("Warm-up"); await see("Cool-down");
    await hidden("Chair Sit to Stand"); await hidden("Wall Sit"); await note();
    if (part === 14) { await press("Get tips for my week"); await see("Demo mode"); await see("Rest is part of the plan"); }
    if (part >= 15) {
      await press("Save this week with tips"); await see("Demo mode"); const plan = url();
      await press("Done"); await see("Now rest a little."); await press("Undo"); await see("The mark is removed.");
      await press("Done"); await page.locator("select[name=effort]").first().selectOption("3"); await press("Done"); await see("do less or skip"); await see("Done: too hard");
      if (part >= 17) { await page.locator("select[name=effort]").first().selectOption("2"); await press("Done"); }
      await go("/plans/"); await see("Workouts done"); await go(plan);
      if (part === 16) { await go("/exercises/?q=&muscle=&equipment=&sore=knee&page=2"); await see("page=1"); await go("/exercises/?q=wall&muscle=&equipment=&sore=knee"); await see("Wall Push-up"); await hidden("Wall Sit"); }
      if (part === 17 || part === 20) { await go("/dashboard/"); await see("There is no target here"); await page.waitForTimeout(1200); }
      if (part === 18) { await go("/api/exercises/"); await see("avoid_for"); await go("/api/plans/"); await see("HTTP 200 OK"); await see("Warm-up"); }
      if (part === 20) {
        await shot("dashboard"); await go("/planner/"); await shot("result");
        await mobile(["/", "/exercises/", "/exercises/1/", "/exercises/add/", "/planner/", plan, "/plans/", "/profile/", "/profile/edit/", "/dashboard/"]);
        await go("/planner/");
      }
    }
  }
});
