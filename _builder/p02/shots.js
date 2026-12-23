require("./common.js")(async ({ part, page, expect, go, see, hidden, save, click, signup, logout, login, admin, daysAgo, photosLoad, extra, mobile, sample, log }) => {
  const report = async (o = {}) => {
    await go("/items/add/");
    await page.selectOption("#id_kind", o.kind || "lost");
    await page.fill("#id_title", o.title || "Blue water bottle");
    await page.selectOption("#id_category", o.category || "bottle");
    await page.selectOption("#id_colour", o.colour || "blue");
    await page.selectOption("#id_place", { label: o.place || "Library" });
    await page.fill("#id_date", daysAgo(o.days ?? 3));
    await page.fill("#id_description", o.text || "Blue steel water bottle with a grey cap. I left it on a table.");
    if (part >= 11) await page.fill("#id_contact", o.contact || "90000 00001");
    if (part >= 12 && o.photo !== null) await page.setInputFiles("#id_photo", sample(o.photo || "lost_bottle.jpg"));
    await save(); await see(o.title || "Blue water bottle"); await see("Back to items");
    return new URL(page.url()).pathname;
  };
  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("Find it faster"); }
  if (part === 6) { await admin("lostfound/item"); await see("10 items"); }
  if (part === 7) { expect(await go("/items/999/") === 404, "404"); await go("/items/1/"); await see("Black laptop bag"); await go("/items/"); await see("White earphones"); }
  if (part === 8) { await report(); await go("/items/"); await see("Blue water bottle"); await go("/items/add/"); }
  if (part === 9) {
    await go("/items/1/edit/"); await page.fill("#id_date", daysAgo(-3)); await page.fill("#id_description", "Short"); await save();
    await see("cannot be in the future"); await see("at least 20 characters");
    await go("/items/2/delete/"); await save(); await see("Item deleted.");
    await go("/items/1/edit/"); await save(); await see("Item updated.");
  }
  if (part === 10) {
    await go("/items/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login");
    await signup("asha"); await login("asha"); await report(); await go("/items/");
  }
  if (part >= 11 && part !== 19) await signup("asha");
  let mine;
  if (part >= 11 && part !== 19) mine = await report();
  if (part === 11) {
    await see("90000 00001");
    await logout(); await signup("ravi"); await go(mine); await hidden("90000 00001"); await see("Hidden");
    expect(await go(mine + "edit/") === 404, "other user can edit"); await go("/"); await login("asha"); await go(mine);
  }
  if (part === 12) {
    await page.goto(page.url()); await photosLoad();
    await go("/items/add/"); await page.setInputFiles("#id_photo", { name: "fake.jpg", mimeType: "image/jpeg", buffer: Buffer.from("not a photo") });
    await page.evaluate(() => document.querySelector("main form").noValidate = true); await save(); await see("Upload a valid image");
    await go(mine);
  }
  const matches = async () => {
    await go(mine); await click("Find matches"); await see("Blue bottle with a star sticker"); await hidden("calculator");
    const s = await page.locator(".match-score").allInnerTexts(); log("scores", s.join(" "), (await page.locator(".match-score").first().locator("xpath=../..").innerText()).replace(/\s+/g, " "));
    expect(parseInt(s[0]) >= 70, "bottle score is low");
  };
  if (part === 13) await matches();
  if (part === 14) { await click("Suggest details from photo"); await see("Demo mode"); expect(await page.inputValue("#id_colour") === "blue", "colour not blue");
    await save(); await see("Item updated."); await see("main colour in the photo is blue"); await click("Suggest details from photo"); }
  if (part >= 15 && part !== 19) {
    await logout(); await signup("ravi");
    const found = await report({ kind: "found", title: "Blue steel bottle", place: "Canteen", days: 1, text: "Blue water bottle found on a table near the door.", contact: "90000 00002", photo: "found_bottle.jpg" });
    await login("asha"); await go(found); await hidden("90000 00002"); await click("Contact the owner of this report");
    await page.fill("#id_message", "My name is written under the cap."); await save(); await see("Hidden until the claim is accepted"); await hidden("90000 00002");
    await login("ravi"); await go("/claims/"); await click("Open"); await click("Accept"); await see("The claim is accepted.");
    await page.fill("#id_text", "Yes, I can see the name. Come to the canteen desk at 4 PM."); await click("Send message"); await see("canteen desk");
    await login("asha"); await go("/claims/"); await click("Open"); await see("90000 00002");
  }
  if (part === 16) { await go("/claims/?status=accepted"); await see("Blue steel bottle"); await go("/items/?q=umbrella"); await see("Red umbrella"); await hidden("Green cricket cap"); await go("/items/?q=bag&kind=&category="); await see("Search"); await photosLoad(); }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("Still lost"); await page.waitForTimeout(1200); }
  if (part === 18) { await go(`/api${mine}matches/`); await see("reasons"); await go("/api/items/"); await see("HTTP 200 OK"); await hidden("90000"); }
  if (part === 20) {
    await extra("dashboard"); await matches(); await photosLoad(); await extra("result");
    await go("/items/"); await extra("items"); await go("/"); await extra("home");
    await mobile(["/", "/items/", mine, mine + "matches/", "/claims/", "/claims/1/", "/dashboard/"]);
    await go(mine + "matches/");
  }
});
