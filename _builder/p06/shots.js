require("./common.js")(async ({ part, page, expect, go, see, hidden, save, click, signup, logout, login, admin, photosLoad, extra, mobile, sample, log }) => {
  const add = async () => {
    await go("/diseases/add/"); await page.selectOption("#id_crop", { label: "Tomato" }); await page.fill("#id_name", "Leaf spot in my garden");
    await page.selectOption("#id_main_sign", "brown"); await page.fill("#id_signs", "Small round spots on the lower leaves after rain."); await page.fill("#id_care", "Remove the leaves and watch the plant.");
    await save(); await see("Leaf spot in my garden"); await see("Back to diseases"); return new URL(page.url()).pathname;
  };
  const upload = async (file, crop, note) => {
    await go("/leaves/upload/"); await page.selectOption("#id_crop", { label: crop }); await page.fill("#id_note", note);
    await page.setInputFiles("#id_photo", sample(`${file}_leaf.jpg`)); await save(); await see("Photo uploaded."); return new URL(page.url()).pathname;
  };
  const check = async (text) => { await click("Check this leaf"); await see(text); log((await page.locator("main").innerText()).replace(/\s+/g, " ").slice(0, 260)); };
  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("signs of disease"); }
  if (part === 6) { await admin("plantcare/disease"); await see("15 diseases"); }
  if (part === 7) { expect(await go("/diseases/999/") === 404, "404"); await go("/diseases/1/"); await see("Kisan Call Centre"); await go("/diseases/"); await see("Stripe rust"); }
  if (part === 8) { await add(); await go("/diseases/add/"); }
  if (part === 9) {
    await go("/diseases/1/edit/"); await page.fill("#id_signs", "Brown"); await save(); await see("at least 20 characters");
    await go("/diseases/2/delete/"); await save(); await see("Disease deleted."); await go("/diseases/1/edit/"); await save(); await see("Disease updated.");
  }
  if (part === 10) { await go("/diseases/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login"); await signup("asha"); await login("asha"); await add(); await go("/diseases/"); }
  if (part >= 11 && part !== 19) await signup("asha");
  if (part === 11) { const u = await add(); await logout(); await signup("ravi"); expect(await go(u) === 404, "private note visible"); await go("/"); await login("asha"); await go(u); }
  if (part === 12) {
    await go("/leaves/upload/"); await page.selectOption("#id_crop", { index: 1 }); await page.setInputFiles("#id_photo", { name: "fake.jpg", mimeType: "image/jpeg", buffer: Buffer.from("no") }); await save(); await see("Upload a valid image");
    const u = await upload("brown_spots", "Tomato", "Plant 2, lower leaf"); await photosLoad();
    await logout(); await signup("ravi"); expect(await go(u) === 404 && await go(u + "photo/") === 404, "photo visible to others"); await go("/"); await login("asha"); await go(u);
  }
  if (part >= 13 && part !== 19) {
    for (const [f, crop, note, text] of [["white_powder", "Mango", "Young leaf", "White areas found"], ["yellow", "Cotton", "Near the gate", "Yellow areas found"], ["healthy", "Tomato", "Plant 1, top leaf", "No clear colour sign found"], ["brown_spots", "Tomato", "Plant 2, lower leaf", "Brown areas found"]]) {
      await upload(f, crop, note); await check(text);
    }
    await see("Early blight"); await see("not certain"); await photosLoad(); if (part >= 14) await see("Demo mode");
  }
  if (part === 14) await page.locator("text=What to do next").scrollIntoViewIfNeeded().then(() => page.evaluate(() => scrollBy(0, 330)));
  if (part === 15) { await go("/history/"); await see("Brown areas"); }
  if (part === 16) { await go("/history/?sign=yellow"); await see("Cotton leaf"); await hidden("Mango leaf"); await go("/diseases/?q=tamatar"); await see("Yellow leaf curl"); await hidden("Stripe rust"); await go("/diseases/"); await see("Search"); }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("With a colour sign"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/checkups/"); await see("advice_source"); await go("/api/diseases/"); await see("HTTP 200 OK"); }
  if (part === 20) {
    await extra("dashboard"); await go("/history/4/"); await photosLoad(); await extra("result"); await go("/leaves/"); await photosLoad(); await extra("leaves"); await go("/history/"); await extra("history");
    await mobile(["/", "/diseases/", "/leaves/", "/leaves/upload/", "/history/", "/history/4/", "/dashboard/"]); await go("/history/4/");
  }
});
