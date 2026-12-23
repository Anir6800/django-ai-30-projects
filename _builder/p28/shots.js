// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
require("./shotkit")(async (t) => {
  const { part, page, expect, go, see, hide, save } = t;
  const day = (n) => new Date(Date.now() + n * 864e5 + 198e5).toISOString().slice(0, 10); // India time
  const add = async (name, cars) => {
    await go("/areas/add/");
    await page.fill("#id_name", name); await page.fill("#id_address", "Paldi"); await page.fill("#id_lat", "23.0120"); await page.fill("#id_lng", "72.5630");
    await page.fill("#id_price_per_hour", "15"); await page.fill("#id_car_slots", String(cars)); await page.fill("#id_bike_slots", "3");
    await save(); await see(name); await see("B3");
  };
  const book = async (area, n, hour, hours, ok) => {
    await go(`/areas/${area}/book/`); await page.selectOption("#id_vehicle", "car"); await page.fill("#id_date", day(n));
    await page.selectOption("#id_hour", String(hour)); await page.selectOption("#id_hours", String(hours)); await page.fill("#id_vehicle_number", "GJ01 XX 0007");
    await save(); await see(ok ? "is booked for you" : "No slot is free at this time");
  };
  const row = (name) => page.locator(".list-group-item", { hasText: name }).innerText();
  const tomorrow11 = `/find/?vehicle=car&date=${day(1)}&hour=11&hours=2&max_km=5&lat=23.03&lng=72.578`;

  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("Find a free parking slot"); }
  if (part === 6) await t.admin("/admin/parking/slot/", "120 slots");
  if (part === 7) { expect(await go("/areas/999/") === 404, "404"); await go("/areas/1/"); await see("C6"); await go("/areas/"); await see("City Mall Parking"); }
  if (part === 8) { await add("Paldi Corner Parking", 2); await go("/areas/add/"); }
  if (part === 9) {
    await go("/areas/1/edit/"); await page.fill("#id_car_slots", "7"); await save(); await see("Parking area updated."); await see("C7");
    await go("/areas/2/delete/"); await save(); await see("Parking area deleted.");
    await go("/areas/1/edit/"); await page.fill("#id_car_slots", "5"); await page.fill("#id_price_per_hour", "900"); await save();
    await see("at most Rs 500"); await see("you cannot remove them");
  }
  if (part === 10) {
    await go("/areas/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login");
    await t.signup("asha"); await t.logout(); await t.login("asha"); await add("Paldi Corner Parking", 2); await go("/areas/");
  }
  if (part >= 11 && part !== 19) await t.signup("asha");
  if (part === 11) {
    await add("Paldi Corner Parking", 2); const url = t.path();
    await t.logout(); await t.signup("ravi"); await go(url); await see("Paldi Corner Parking"); expect(await go(url + "edit/") === 404, "other user can edit");
    await go("/"); await t.logout(); await t.login("asha"); await go("/areas/"); await see("My parking");
  }
  if (part === 12) { await go("/areas/add/"); await page.click("#map", { position: { x: 200, y: 200 } }); expect((await page.inputValue("#id_lat")).startsWith("23."), "pick on form"); }
  if (part >= 12 && part !== 19) {
    await go("/find/"); await page.selectOption("#id_max_km", "10"); await page.click("main >> text=Search"); await page.waitForLoadState("networkidle");
    await t.pins(9); // 8 areas and "You"
    const before = await page.inputValue("#id_lat"); await page.click("#map", { position: { x: 480, y: 60 } });
    expect(await page.inputValue("#id_lat") !== before, "map click did not fill the form");
    await page.selectOption("#id_max_km", "2"); await page.click("main >> text=Search"); await page.waitForLoadState("networkidle"); await page.waitForSelector(".pin");
    const few = await page.locator(".list-group-item").count(); expect(few < 8, "2 km shows all areas"); await go("/find/");
  }
  if (part >= 13 && part !== 19) {
    await go("/areas/1/"); expect(await page.locator(".slot").count() === 12, "12 slots");
    await go(tomorrow11); expect((await row("Old Market")).includes("Full"), "market is not full"); await t.extra(`find-${part}`);
    await page.locator(".list-group-item", { hasText: "City Mall" }).getByRole("link", { name: "Book" }).click();
    expect(await page.inputValue("#id_date") === day(1) && await page.inputValue("#id_hour") === "11", "time was not copied to the booking");
    await page.fill("#id_vehicle_number", "HELLO"); await save(); await see("a number like GJ01AB1234");
    await page.fill("#id_vehicle_number", "gj01 xx 0007"); await save(); await see("is booked for you"); await see("Rs 60"); await t.extra(`ticket-${part}`);
    await add("Paldi Corner Parking", 1); const id = t.path().match(/\d+/)[0];
    await book(id, 2, 9, 3, true); const mine = t.path(); await book(id, 2, 11, 1, false); await book(id, 2, 12, 1, true);
    await go("/"); await t.logout(); await t.signup("ravi"); expect(await go(mine) === 404, "other user sees my ticket");
    if (part >= 15) {
      expect(await go(`/areas/${id}/bookings/`) === 404, "other user sees vehicle numbers");
      await go("/"); await t.logout(); await t.login("asha"); await go(`/areas/${id}/bookings/`); await see("Bookings today at");
      await go(`/areas/${id}/delete/`); await see("you cannot delete this area");
      await go("/bookings/"); await page.locator("tr", { hasText: "Paldi" }).first().getByRole("button", { name: "Cancel" }).click(); await see("The slot is free again"); await see("Cancelled");
      await book(id, 2, 12, 1, true); await go("/bookings/");
    } else { await go(tomorrow11); await page.waitForTimeout(500); await page.evaluate(() => window.scrollTo(0, 200)); }
  }
  if (part === 14) {
    await go("/areas/1/busy/?day=9"); await go("/areas/1/busy/?day=5"); await see("Average error"); await see("Simple average"); await see("Machine learning (KNN)");
    expect(await page.locator(".progress").count() === 17, "17 bars"); await t.extra("busy-14");
    for (let i = 1; i <= 8; i++) { await go(`/areas/${i}/busy/`); console.log(i, (await page.locator("tbody").innerText()).replace(/\s+/g, " ")); }
    await go("/areas/1/busy/?day=5");
  }
  if (part === 16) {
    await go("/bookings/?show=cancelled"); expect(await page.locator("tbody tr").count() === 1, "one cancelled booking"); await go("/bookings/?show=finished"); await see("No bookings found");
    await go("/areas/?vehicle=car&sort=price&page=2"); expect(await page.locator(".row .card").count() === 3, "page 2");
    await go("/areas/?q=garden"); expect(await page.locator(".row .card").count() === 1, "garden search"); await go("/areas/");
  }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("My bookings"); await page.waitForTimeout(1200); }
  if (part === 18) {
    await go("/api/bookings/"); await see("Coming"); await go("/api/areas/free/?lat=23.03&lng=72.578&vehicle=car&hours=2&start=" + day(1) + "T10:20"); await see("Use a full hour");
    await go("/api/areas/free/?lat=23.03&lng=72.578&vehicle=car&hours=2&start=" + day(1) + "T11:00"); await see("HTTP 200 OK"); await see("free");
  }
  if (part === 20) {
    await t.extra("dashboard");
    await go(tomorrow11); await page.waitForTimeout(500); await page.evaluate(() => window.scrollTo(0, 230)); await t.extra("result");
    await t.mobile(["/", "/areas/", "/areas/1/", "/find/", "/areas/1/book/", "/areas/1/busy/", "/bookings/", "/dashboard/"]);
    await go(tomorrow11); await page.waitForTimeout(500);
  }
}, {});
