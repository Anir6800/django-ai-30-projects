require("./common.js")(async ({ part, page, expect, go, see, hidden, save, click, signup, logout, login, admin, photosLoad, extra, mobile, sample, log }) => {
  const add = async () => {
    await go("/plants/add/"); await page.fill("#id_name", "Jasmine"); await page.fill("#id_local_name", "Mogra"); await page.selectOption("#id_plant_type", { label: "Shrub" });
    for (const [k, v] of [["shape", "oval"], ["edge", "smooth"], ["size", "medium"], ["smell", "no"], ["colour", "dark"]]) await page.selectOption(`#id_leaf_${k}`, v);
    await page.fill("#id_care", "Needs sunlight and water every day in summer.");
    await save(); await see("Jasmine (Mogra)"); await see("Back to plants"); return new URL(page.url()).pathname;
  };
  const upload = async (file, note, answers) => {
    await go("/leaves/upload/"); await page.setInputFiles("#id_photo", sample(`${file}_leaf.jpg`)); await page.fill("#id_note", note);
    for (const [i, k] of ["shape", "edge", "size", "smell"].entries()) await page.selectOption(`#id_leaf_${k}`, answers[i]);
    await save(); await see("Photo uploaded."); return new URL(page.url()).pathname;
  };
  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("Which plant is this?"); }
  if (part === 6) { await admin("plantid/plant"); await see("15 plants"); }
  if (part === 7) { expect(await go("/plants/999/") === 404, "404"); await go("/plants/1/"); await see("Never eat a plant"); await go("/plants/"); await see("Peepal"); }
  if (part === 8) { await add(); await go("/plants/add/"); }
  if (part === 9) {
    await go("/plants/1/edit/"); await page.fill("#id_care", "Sun"); await save(); await see("at least 20 characters");
    await go("/plants/2/delete/"); await save(); await see("Plant deleted."); await go("/plants/1/edit/"); await save(); await see("Plant updated.");
  }
  if (part === 10) { await go("/plants/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login"); await signup("asha"); await login("asha"); await add(); await go("/plants/"); }
  if (part >= 11 && part !== 19) await signup("asha");
  if (part === 11) { const u = await add(); await logout(); await signup("ravi"); expect(await go(u) === 404, "private plant visible"); await go("/"); await login("asha"); await go("/plants/"); await see("Added by me"); await go(u); }
  if (part === 12) {
    await go("/leaves/upload/"); await page.setInputFiles("#id_photo", { name: "fake.jpg", mimeType: "image/jpeg", buffer: Buffer.from("no") }); await save(); await see("Upload a valid image");
    const u = await upload("hibiscus", "Near the college gate", ["oval", "", "medium", ""]); await photosLoad(); await see("Edge: Not sure");
    await click("Change answers"); await page.selectOption("#id_leaf_edge", "toothed"); await save(); await see("Edge: Small teeth");
    await logout(); await signup("ravi"); expect(await go(u) === 404 && await go(u + "photo/") === 404, "photo visible to others"); await go("/"); await login("asha"); await go(u);
  }
  if (part >= 13 && part !== 19) {
    for (const [f, note, answers, plant, sure] of [
      ["mango", "Garden of a friend", ["long", "smooth", "large", ""], "1. Mango (Aam)", "Confidence: fair"],
      ["money_plant", "Pot at the window", ["heart", "smooth", "medium", "no"], "1. Money plant", "Confidence: fair"],
      ["neem", "Near the bus stop", ["feather", "toothed", "medium", "no"], "1. Neem", "Confidence: good"],
      ["hibiscus", "Near the college gate", ["oval", "toothed", "medium", "no"], "1. Hibiscus (Gudhal)", "Confidence: good"]]) {
      await upload(f, note, answers); await click("Find the plant"); await see(plant); await see(sure); await see("Never eat a plant"); if (part >= 14) await see("Demo mode");
      log((await page.locator("main").innerText()).replace(/\s+/g, " ").slice(0, 700));
      if (part >= 15 && (f !== "hibiscus" || part >= 16)) { await click("This is my plant"); await see("Your choice"); }
    }
    await photosLoad();
  }
  if (part === 14) await page.locator("text=Second opinion").scrollIntoViewIfNeeded().then(() => page.evaluate(() => scrollBy(0, 200)));
  if (part === 15) { await go("/history/"); await see("Money plant, 100 of 100"); await see("Not chosen"); await go("/history/4/"); await click("This is my plant"); }
  if (part === 16) { await go("/history/?confidence=good"); await see("Near the bus stop"); await hidden("Pot at the window"); await go("/plants/?q=gudhal"); await see("Hibiscus"); await hidden("Neem"); await go("/plants/?shape=heart"); await see("Peepal"); await hidden("Hibiscus"); await go("/plants/"); await see("Search"); }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("Plants you confirmed"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/identifications/"); await see("reasons"); await go("/api/plants/"); await see("HTTP 200 OK"); }
  if (part === 20) {
    await extra("dashboard"); await go("/history/4/"); await photosLoad(); await extra("result"); await go("/leaves/"); await photosLoad(); await extra("leaves"); await go("/history/"); await extra("history"); await go("/plants/5/"); await extra("plant");
    await mobile(["/", "/plants/", "/leaves/", "/leaves/1/", "/leaves/upload/", "/history/", "/history/4/", "/dashboard/"]); await go("/history/4/");
  }
});
