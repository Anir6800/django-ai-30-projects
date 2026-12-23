// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
require("./shotkit")(async (t) => {
  const { part, page, expect, go, see, hide, save } = t;
  const offer = async (name, phone) => {
    await go("/providers/add/");
    await page.fill("#id_name", name); await page.selectOption("#id_category", "electrician");
    await page.selectOption("#id_area", { label: "Navrangpura, Ahmedabad" });
    await page.fill("#id_rate", "220"); await page.fill("#id_about", "Fans, lights and small repairs."); await page.fill("#id_phone", phone);
    await save(); await see(name);
  };
  const open = async (name) => { await go("/providers/?q=" + encodeURIComponent(name)); await page.getByRole("link", { name: "Read more" }).first().click(); await see(name); };
  const book = async (id, days, hour, problem) => {
    await go(`/providers/${id}/book/`);
    await page.fill("#id_problem", problem); await page.click("text=Write my message"); await see("Demo mode");
    expect((await page.inputValue("#id_message")).includes("Could you please tell me"), "message was not written");
    await page.fill("#id_date", new Date(Date.now() + days * 864e5 + 198e5).toISOString().slice(0, 10)); // India time
    await page.selectOption("#id_hour", String(hour)); await page.click("text=Send booking request"); await see("Booking request sent");
  };
  const mark = (x) => page.click(`text=Mark as ${x}`);

  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("Find a good helper"); }
  if (part === 6) await t.admin("/admin/services_app/provider/", "24 providers");
  if (part === 7) { expect(await go("/providers/999/") === 404, "404"); await go("/providers/1/"); await see("after an accepted booking"); await hide("0000000"); await go("/providers/"); await see("Bright Spark Electric"); }
  if (part === 8) { await offer("Asha Electric Help", "0000000050"); await go("/providers/add/"); }
  if (part === 9) {
    await go("/providers/1/edit/"); await page.fill("#id_phone", "12345"); await page.fill("#id_rate", "5"); await save();
    await see("10-digit phone number"); await see("between Rs 50 and Rs 5000");
    await go("/providers/2/delete/"); await save(); await see("Provider deleted.");
    await go("/providers/1/edit/"); await save(); await see("Provider updated.");
  }
  if (part === 10) {
    await go("/providers/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login");
    await t.signup("asha"); await t.logout(); await t.login("asha"); await offer("Asha Electric Help", "0000000050"); await go("/providers/");
  }
  if (part >= 11 && part !== 19) await t.signup("asha");
  if (part === 11) {
    await offer("Asha Electric Help", "0000000050"); await see("0000000050"); const url = t.path();
    await t.logout(); await t.signup("ravi"); await go(url); await see("Asha Electric Help"); await hide("0000000050");
    expect(await go(url + "edit/") === 404, "other user can edit");
    await go("/"); await t.logout(); await t.login("asha"); await go("/providers/"); await see("My service");
  }
  if (part === 12 || part === 13 || part >= 16 && part !== 19) {
    await go("/nearby/"); const all = await page.locator(".list-group-item").count();
    const before = await page.inputValue("#id_lat"); await page.click("#map", { position: { x: 560, y: 60 } });
    expect(await page.inputValue("#id_lat") !== before, "map click did not fill the form");
    await page.click("main >> text=Search"); await page.waitForLoadState("networkidle"); await page.waitForSelector(".pin");
    await go("/nearby/?category=electrician&max_km=5&lat=23.03&lng=72.578"); const few = await page.locator(".list-group-item").count();
    expect(few < all && few > 0, `5 km shows ${few}, all shows ${all}`);
    await go("/nearby/?category=electrician&max_km=10&lat=23.03&lng=72.578"); await page.waitForTimeout(500);
    console.log("part", part, few, all, (await page.locator(".list-group").innerText()).replace(/\n/g, " | "));
    if (part >= 13) await see("Score 79");
    if (part >= 13) await page.locator("h2:has-text('found')").evaluate((e) => window.scrollTo(0, e.getBoundingClientRect().top - 420));
    await t.extra(`nearby-${part}`);
  }
  if (part === 14) { await go("/providers/5/book/"); await page.fill("#id_problem", "The ceiling fan makes noise and is slow"); await save(); await see("Demo mode"); await see("switch off the main power"); }
  if (part >= 15 && part !== 19) {
    await book(5, 0, 19, "The ceiling fan makes noise and is slow"); await see("0000000005"); await mark("completed");
    await page.selectOption("#id_stars", "5"); await page.fill("#id_comment", "Fixed the fan in 30 minutes."); await page.click("text=Save review"); await see("Thank you for your review");
    await book(9, 1, 11, "The kitchen tap is leaking"); await hide("Mark as completed");
    await book(21, 2, 12, "My laptop is very slow"); await mark("cancelled");
    await go("/"); await t.logout(); await t.signup("ravi"); await offer("Ravi Home Electric", "0000000077"); const id = t.path().match(/\d+/)[0];
    await go("/"); await t.logout(); await t.login("asha"); await book(id, 1, 15, "Two switches are broken"); await hide("0000000077"); const url = t.path();
    await go("/"); await t.logout(); await t.login("ravi"); await go(url); await see("Two switches are broken");
    if (part !== 17) { await mark("accepted"); await see("Booking is now: Accepted"); }
    await go("/"); await t.logout(); await t.login("asha"); await go(url); if (part !== 17) await see("0000000077");
    await go("/bookings/");
  }
  if (part === 16) { await go("/bookings/?status=completed"); await see("Bright Spark"); await go("/providers/?q=laptop"); expect(await page.locator(".row .card").count() === 2, "laptop search"); }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("My bookings"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/bookings/"); await see("0000000077"); await go("/api/providers/nearby/?lat=23.03&lng=72.56"); await see("score"); await hide("00000000"); await go("/api/providers/"); await see("HTTP 200 OK"); await hide("00000000"); }
  if (part === 20) {
    await t.extra("dashboard");
    await go("/nearby/?category=electrician&max_km=10&lat=23.03&lng=72.578"); await page.waitForTimeout(500);
    await page.evaluate(() => window.scrollTo(0, 260)); await t.extra("result");
    await t.mobile(["/", "/providers/", "/providers/5/", "/nearby/", "/providers/6/book/", "/bookings/", "/bookings/1/", "/dashboard/"]);
    await go("/nearby/?category=electrician&max_km=10&lat=23.03&lng=72.578"); await page.waitForTimeout(500);
  }
}, {});
