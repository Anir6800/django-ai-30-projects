// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
require("./shotkit")(async (t) => {
  const { part, page, expect, go, see, hide, save } = t;
  const donor = async (name, group, phone) => {
    await go("/donors/add/");
    await page.fill("#id_name", name); await page.selectOption("#id_blood_group", group);
    await page.selectOption("#id_area", { label: "Navrangpura, Ahmedabad" });
    await page.fill("#id_phone", phone); await page.check("#id_consent"); await save();
  };
  const need = async (group, hospital) => {
    await go("/needs/add/"); await t.pins(8);
    await page.selectOption("#id_blood_group", group); await page.fill("#id_hospital", hospital);
    if (part === 12) {
      await page.fill("#id_lat", "23"); await page.fill("#id_lng", "72"); await page.fill("#id_needed_by", "2020-01-01");
      await save(); await see("today or a later date");
      await page.fill("#id_needed_by", new Date(Date.now() + 2 * 864e5).toISOString().slice(0, 10));
    }
    await page.click("#map", { position: { x: 330, y: 150 } });
    expect((await page.inputValue("#id_lat")).startsWith("23."), "map click did not fill the form");
    await save(); await see(`${group} blood at ${hospital}`);
  };

  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("Find a blood donor"); }
  if (part === 6) await t.admin("/admin/donors/donor/", "24 donors");
  if (part === 7) { expect(await go("/donors/999/") === 404, "404"); await go("/donors/1/"); await see("108 or 112"); await hide("0000000"); await go("/donors/"); await see("Aarav S."); await hide("Aarav Sample"); }
  if (part === 8) { await donor("Asha Patel", "O+", "0000000050"); await see("Asha P."); await go("/donors/add/"); }
  if (part === 9) {
    await go("/donors/1/edit/"); await page.fill("#id_phone", "12345"); await page.fill("#id_last_donation", "2099-01-01"); await save();
    await see("10-digit phone number"); await see("in the future");
    await go("/donors/2/delete/"); await save(); await see("Donor deleted.");
    await go("/donors/1/edit/"); await save(); await see("Donor updated.");
  }
  if (part === 10) {
    await go("/donors/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login");
    await t.signup("asha"); await t.logout(); await t.login("asha"); await donor("Asha Patel", "O+", "0000000050"); await go("/donors/");
  }
  if (part >= 11 && part !== 19) await t.signup("asha");
  if (part === 11) {
    await donor("Asha Patel", "A+", "0000000050"); await see("0000000050"); const url = t.path();
    await go("/donors/add/"); expect(t.path().endsWith("/edit/"), "second profile is possible");
    await t.logout(); await t.signup("ravi"); await go(url); await see("Asha P."); await hide("0000000050"); await hide("Asha Patel");
    expect(await go(url + "edit/") === 404, "other user can edit");
    await go("/"); await t.logout(); expect((await go("/donors/"), page.url()).includes("login"), "guest can see donors");
    await t.login("asha"); await go("/donors/");
  }
  if (part === 12) { await need("O+", "City Hospital"); await go("/needs/add/"); await page.click("#map", { position: { x: 330, y: 150 } }); await page.waitForTimeout(500); }
  if (part >= 13 && part !== 19) {
    await need("O+", "City Hospital"); await see("Same group"); await hide("Kabir D."); await hide("Om S."); // both donated recently
    console.log("part", part, (await page.locator(".list-group").innerText()).replace(/\n/g, " | "));
    if (part >= 14) { await save(); await see("Demo mode"); await see("completely fine to say no"); }
    await page.waitForTimeout(500);
  }
  if (part >= 15 && part !== 19) { // the real flow with two accounts
    const url = t.path();
    await go("/"); await t.logout(); await t.signup("ravi"); await donor("Ravi Shah", "O+", "0000000077");
    await go("/"); await t.logout(); await t.login("asha"); await go(url);
    const ask = (name) => page.locator(".list-group-item", { hasText: name }).getByRole("button", { name: "Ask" }).click();
    await ask("Ravi S."); await see("Request sent to Ravi S."); await hide("0000000077");
    await ask("Aarav S."); await see("0000000001"); // sample donors accept at once
    await ask("Diya S.");
    if (part >= 17) { await need("AB+", "Heart Clinic"); await ask("Riya D."); await ask("Neel T."); }
    await go("/"); await t.logout(); await t.login("ravi"); await go("/requests/"); await see("share my phone number");
    if (part !== 17) { await page.click("text=Yes, share my phone number"); await see("Your answer was saved."); }
    await go("/"); await t.logout(); await t.login("asha"); await go("/requests/");
    if (part !== 17) await see("0000000077"); else await hide("0000000077");
  }
  if (part === 16) { await go("/requests/?status=accepted"); await see("0000000077"); await go("/donors/?q=naroda&group=O%2B"); await see("Kabir D."); await hide("Aarav S."); await go("/donors/?q=naroda"); }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("Donors who can give today"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/requests/"); await see("0000000077"); await go("/api/needs/1/matches/"); await see("km"); await go("/api/donors/"); await see("HTTP 200 OK"); await hide("00000000"); }
  if (part === 20) {
    await t.extra("dashboard");
    await go("/needs/1/"); await page.waitForTimeout(500); await t.extra("result");
    await t.mobile(["/", "/donors/", "/needs/", "/needs/add/", "/needs/1/", "/requests/", "/dashboard/"]);
    await go("/needs/1/"); await page.waitForTimeout(500);
  }
}, {});
