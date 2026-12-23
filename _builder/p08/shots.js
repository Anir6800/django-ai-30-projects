// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
require("./shotkit")(async (t) => {
  const { part, page, expect, go, see, save } = t;
  const addPlace = async () => {
    await go("/places/add/");
    await page.fill("#id_name", "College Lake"); await page.fill("#id_city", "Ahmedabad");
    await page.fill("#id_lat", "23.03"); await page.fill("#id_lng", "72.55");
    await page.fill("#id_about", "A small lake behind our college."); await save(); await see("College Lake");
  };
  const addTrip = async (city, budget, end = "21:00") => {
    await go(`/trips/add/?city=${city}`); await t.pins(9); // 8 places and the start point
    if (part === 12) {
      const before = await page.inputValue("#id_start_lat");
      await page.click("#map", { position: { x: 60, y: 60 } });
      expect(await page.inputValue("#id_start_lat") !== before, "map click did not fill the form");
      await page.fill("#id_date", "2020-01-01"); await save(); await see("today or a later date");
      const d = new Date(Date.now() + 2 * 864e5); await page.fill("#id_date", d.toISOString().slice(0, 10));
    }
    await page.fill("#id_budget", String(budget)); await page.fill("#id_end_time", end); await save();
    await see(city); await see("match your interests");
  };
  const plan = async (city, budget, end) => { await addTrip(city, budget, end); await save(); await page.waitForSelector(".pin"); await see("stops</strong>"); };

  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("Plan a full day trip"); }
  if (part === 6) await t.admin("/admin/travel/place/", "24 places");
  if (part === 7) { expect(await go("/places/999/") === 404, "404"); await go("/places/1/"); await see("Usual visit"); await go("/places/"); await see("Sabarmati Ashram"); }
  if (part === 8) { await addPlace(); await go("/places/add/"); }
  if (part === 9) {
    await go("/places/1/edit/"); await page.fill("#id_closes", "05:00"); await save(); await see("after opening time");
    await go("/places/2/delete/"); await save(); await see("Place deleted.");
    await go("/places/1/edit/"); await save(); await see("Place updated.");
  }
  if (part === 10) {
    await go("/places/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login");
    await t.signup("asha"); await t.logout(); await t.login("asha"); await addPlace(); await go("/places/");
  }
  if (part >= 11 && part !== 19) await t.signup("asha");
  if (part === 11) {
    await addPlace(); const url = t.path();
    await t.logout(); await t.signup("ravi"); expect(await go(url) === 404, "private place is visible");
    await go("/"); await t.logout(); await t.login("asha"); await go("/places/");
  }
  if (part === 12) { await addTrip("Jaipur", 1000); await go("/trips/add/?city=Ahmedabad"); await t.pins(9); await page.waitForTimeout(500); }
  if (part >= 13 && part !== 19) {
    if (part >= 15) { await plan("Mumbai", 1200); await plan("Ahmedabad", 700, "23:00"); }
    await plan("Jaipur", 1000);
    console.log("part", part, await page.locator("main strong").first().innerText(), await page.locator(".timeline").innerText());
    if (part >= 14) await see("Demo mode");
    await page.waitForTimeout(500);
  }
  if (part === 14) await page.getByText("Travel tips").scrollIntoViewIfNeeded();
  if (part === 15) await go("/plans/");
  if (part === 16) { await go("/plans/?city=Jaipur"); await see("Jaipur"); await go("/places/?q=jaipur"); await see("Amber Fort"); }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("Average cost"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/plans/"); await see("tips_source"); await go("/api/places/"); await see("HTTP 200 OK"); }
  if (part === 20) {
    await t.extra("dashboard");
    await go("/plans/1/"); await page.waitForTimeout(500); await t.extra("result");
    await t.mobile(["/", "/places/", "/trips/add/", "/plans/", "/plans/1/", "/dashboard/"]);
    await go("/plans/1/"); await page.waitForTimeout(500);
  }
}, {});
