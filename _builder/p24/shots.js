// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
require("./shotkit")(async (t) => {
  const { part, page, expect, go, see, hide, save } = t;
  // Date and time in India, some days and hours from now.
  const when = (days, hours = 0) => new Date(Date.now() + days * 864e5 + hours * 36e5 + 198e5).toISOString().slice(0, 16);
  const add = async (name, species, breed) => {
    await go("/pets/add/");
    await page.fill("#id_name", name); await page.selectOption("#id_species", species); await page.fill("#id_breed", breed);
    await page.fill("#id_birth_date", when(-500).slice(0, 10)); await page.fill("#id_weight", "11.4"); await page.fill("#id_notes", "Likes carrots.");
    await save(); await see(name); await see("1 year");
  };
  const remind = async (pet, kind, title, time, repeat) => {
    await go(pet + "reminders/add/"); expect((await page.inputValue("#id_due_at")).length === 16, "time box is empty");
    await page.selectOption("#id_kind", kind); await page.fill("#id_title", title); await page.fill("#id_due_at", time); await page.selectOption("#id_repeat", repeat);
    await save();
  };
  const done = async (title) => { await go("/reminders/"); await page.locator(".border-top", { hasText: title }).getByRole("button", { name: "Done" }).click(); await see("Well done!"); };

  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("Take good care of your pet"); }
  if (part === 6) await t.admin("/admin/pets/pet/", "6 pets");
  if (part === 7) { expect(await go("/pets/999/") === 404, "404"); await go("/pets/1/"); await see("Loves long walks"); await go("/pets/"); await see("3 years old"); await see("4 months old"); }
  if (part === 8) { await add("Tiger", "dog", "Beagle"); await go("/pets/add/"); }
  if (part === 9) {
    await go("/pets/1/edit/"); await save(); await see("Pet updated.");
    await go("/pets/2/delete/"); await save(); await see("Pet deleted.");
    await go("/pets/1/edit/"); await page.fill("#id_birth_date", when(30).slice(0, 10)); await page.fill("#id_weight", "500"); await save();
    await see("cannot be in the future"); await see("at most 120 kg");
  }
  if (part === 10) {
    await go("/pets/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login");
    await t.signup("asha"); await t.logout(); await t.login("asha"); await add("Tiger", "dog", "Beagle"); await go("/pets/");
  }
  if (part >= 11 && part !== 19) {
    await t.signup("asha"); await add("Tiger", "dog", "Beagle"); const mine = t.path();
    await t.logout(); await t.signup("ravi"); expect(await go(mine) === 404, "other user sees the pet");
    await go("/pets/"); await hide("Tiger"); await t.logout(); await t.login("asha"); await go(mine); await go("/pets/"); if (part < 16) await see("My pet");
    if (part >= 12) {
      await remind(mine, "food", "Old meal", when(-1), "none"); await see("a time in the future");
      await remind(mine, "food", "Evening meal", when(0, 2), "daily"); await see("Reminder added.");
      await remind(mine, "vaccine", "Rabies vaccine", when(20), "yearly"); await remind(mine, "bath", "Bath with dog shampoo", when(3), "none");
      await remind(mine, "walk", "Wrong one", when(1), "none"); await page.locator(".border-top", { hasText: "Wrong one" }).getByRole("button").click(); await see("Reminder deleted."); await hide("Wrong one");
    }
    if (part >= 13) {
      await go("/reminders/"); await see("Next 7 days"); await see("Later"); await done("Evening meal"); await see("Next time: "); await done("Bath with dog"); await hide("Next time: "); await go("/reminders/"); await hide("Bath with dog");
      await remind(mine, "cleaning", "Wash the food bowl", when(0, 1), "daily");
      if (part === 13) await see(">Done</span>");
      await go("/reminders/");
    }
    if (part >= 15) {
      await go("/reminders/email/"); await page.fill("#id_email", "asha@example.com"); await save(); await see("Email settings saved.");
      await done("Rabies vaccine"); await done("Wash the food bowl"); await done("Evening meal"); await go("/history/"); expect(await page.locator("tbody tr").count() === 5, "5 lines in the history");
    }
    if (part === 16) {
      await go("/history/?kind=vaccine"); expect(await page.locator("tbody tr").count() === 1, "vaccine filter");
      await go("/pets/?page=2"); expect(await page.locator(".row .card").count() === 1, "page 2"); await go("/pets/?mine=1"); expect(await page.locator(".row .card").count() === 1, "my pets");
      await go("/pets/?q=labrador"); expect(await page.locator(".row .card").count() === 1, "search"); await go("/pets/?species=dog"); expect(await page.locator(".row .card").count() === 3, "dogs"); await go("/pets/");
    }
  }
  if (part >= 14 && part !== 19) {
    const back = t.path(); await go("/pets/2/tips/"); await see("call a vet");
    await page.click("text=Food and water"); await see("Demo mode"); await see("made for cats"); await t.extra(`tips-${part}`); if (part !== 14) await go(back);
  }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("Overdue now"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/pets/"); await see("Tiger"); await hide("Bruno"); await go("/api/reminders/"); await see("Evening meal"); await see("Next 7 days"); }
  if (part === 20) {
    await t.extra("dashboard");
    await t.mobile(["/", "/pets/", "/pets/7/", "/reminders/", "/history/", "/pets/1/tips/", "/pets/7/reminders/add/", "/dashboard/"]);
    await remind("/pets/7/", "walk", "Morning walk", when(1), "daily"); await go("/reminders/"); await t.extra("result");
  }
}, {});
