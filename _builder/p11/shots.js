require("./common.js")(async ({ part, page, expect, go, see, hidden, save, click, signup, logout, login, admin, photosLoad, extra, mobile, sample, log }) => {
  const add = async (title = "Our boat trip", topic = "Travel", mood = "calm", photo = "beach.jpg", caption = "") => {
    await go("/posts/add/"); await page.fill("#id_title", title); await page.selectOption("#id_topic", { label: topic }); await page.selectOption("#id_mood", mood);
    await page.fill("#id_caption", caption); await page.fill("#id_hashtags", "Boat, #sea sea");
    if (part >= 12) await page.setInputFiles("#id_photo", sample(photo));
    await save(); await see(title); await see("Back to posts"); return new URL(page.url()).pathname;
  };
  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("Get a caption for your photo"); }
  if (part === 6) { await admin("captions/post"); await see("7 posts"); }
  if (part === 7) { expect(await go("/posts/999/") === 404, "404"); await go("/posts/1/"); await see("#matchday"); await go("/posts/"); await see("Sunset on the hill"); }
  if (part === 8) { await add(); await go("/posts/add/"); }
  if (part === 9) {
    await add(); await see("#boat #sea"); await click("Edit"); await page.fill("#id_hashtags", "a b c d e f g h i j k"); await save(); await see("at most 10 hashtags");
    await go("/posts/2/delete/"); await save(); await see("Post deleted."); await go("/posts/1/edit/"); await save(); await see("Post updated.");
  }
  if (part === 10) { await go("/posts/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login"); await signup("asha"); await login("asha"); await add(); await go("/posts/"); }
  if (part >= 11 && part !== 19) await signup("asha");
  if (part === 11) { const u = await add(undefined, undefined, undefined, undefined, "The sea has no traffic."); await logout(); await signup("ravi"); expect(await go(u) === 404, "private post visible"); await go("/"); await login("asha"); await go("/posts/"); await see("My post"); }
  if (part === 12) {
    await go("/posts/add/"); await page.fill("#id_title", "x"); await page.selectOption("#id_topic", { index: 1 }); await page.selectOption("#id_mood", "calm");
    await page.setInputFiles("#id_photo", { name: "fake.jpg", mimeType: "image/jpeg", buffer: Buffer.from("no") }); await save(); await see("Upload a valid image");
    const u = await add("Top of the hill", "Nature", "calm", "sunset.jpg", "The sky did all the work."); await photosLoad();
    await logout(); await signup("ravi"); expect(await go(u + "photo/") === 404, "photo visible to others"); await go("/"); await login("asha"); await go("/posts/"); await photosLoad();
  }
  if (part >= 13 && part !== 19) {
    const list = part >= 15 ? [["Top of the hill", "Nature", "proud", "sunset.jpg"], ["Sunday lunch at home", "Food", "happy", "food.jpg"], ["Our boat trip", "Travel", "calm", "beach.jpg"]] : [["Our boat trip", "Travel", "calm", "beach.jpg"]];
    for (const p of list) {
      await add(...p); await click("Suggest captions"); expect(await page.locator(".caption").count() === 3, "not 3 captions"); if (part >= 14) await see("Demo mode");
      log((await page.locator("main").innerText()).replace(/\s+/g, " "));
      if (part >= 15) { await page.locator("text=Use this caption").nth(1).click(); await page.waitForLoadState("networkidle"); await see("Caption saved."); }
    }
    await photosLoad();
  }
  if (part === 15) {
    await page.context().grantPermissions(["clipboard-read", "clipboard-write"]); await page.click("#copy-button"); await page.waitForTimeout(300); await see("Copied");
    await go("/history/"); await see("Our boat trip"); await go("/history/3/");
  }
  if (part === 16) { await go("/history/?mood=proud"); await see("Top of the hill"); await hidden("Our boat trip"); await go("/posts/?q=biryani"); await see("Lunch made by me"); await hidden("My dog"); await go("/posts/"); await see("Search"); await photosLoad(); }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("Posts with a caption"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/suggestions/"); await see("facts"); await go("/api/posts/"); await see("HTTP 200 OK"); }
  if (part === 20) {
    await extra("dashboard"); await go("/history/3/"); await photosLoad(); await extra("result"); await go("/posts/"); await extra("posts"); await go("/posts/10/"); await photosLoad(); await extra("post");
    await mobile(["/", "/posts/", "/posts/10/", "/history/", "/history/3/", "/dashboard/"]); await go("/history/3/");
  }
});
