// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
require("./kit.js")(["/", "/movies/", "/movies/1/", "/pick/", "/watchlist/", "/dashboard/", "/history/", "/history/1/"], async (t) => {
  const { part, page, go, see, notSee, save, signup, login, logout, expect } = t;
  const addFilm = async () => {
    await go("/movies/add/");
    await page.fill("#id_title", "The Hostel Kitchen"); await page.selectOption("#id_genre", "comedy");
    await page.check("input[value=funny]"); await page.fill("#id_minutes", "35");
    await page.fill("#id_description", "Our short college film about six friends and one pressure cooker.");
    await save(); await see("The Hostel Kitchen");
  };
  const watch = async (title, status, rating) => {
    await go(part >= 16 ? `/movies/?q=${encodeURIComponent(title)}` : "/movies/");
    await page.locator(".card", { has: page.locator("h2", { hasText: title }) }).first().locator("a").click();
    await page.selectOption("#id_status", status); await page.selectOption("#id_rating", rating); await page.click("text=Save to my list");
    await see("watchlist is updated"); await see(title);
  };
  const pick = async (moods, genre, language, time) => {
    await go("/pick/"); for (const m of moods) await page.check(`input[value=${m}]`);
    await page.selectOption("#id_genre", genre); await page.selectOption("#id_language", language); await page.selectOption("#id_max_minutes", time);
    await save(); await page.waitForSelector(".score");
  };
  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("right film for your mood"); }
  if (part === 6) { await t.admin("/admin/movies/movie/"); await see("24 movies"); }
  if (part === 7) { expect(await go("/movies/999/") === 404, "404"); await go("/movies/"); await page.click("text=Read more >> nth=0"); await see("108 minutes"); await go("/movies/"); await see("Laddoo Heist"); }
  if (part === 8) { await addFilm(); await go("/movies/add/"); }
  if (part === 9) {
    await go("/movies/1/edit/"); expect(await page.isChecked("input[value=relaxing]"), "moods not ticked");
    await page.fill("#id_description", "Too short"); await save(); await see("at least 30 characters");
    await go("/movies/2/delete/"); await save(); await see("Film deleted.");
    await go("/movies/1/edit/"); await save(); await see("Film updated.");
  }
  if (part === 10) {
    await go("/movies/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login");
    await signup("asha"); await logout(); await login("asha"); await addFilm(); await go("/movies/");
  }
  if (part >= 11 && part !== 19) await signup("asha");
  if (part === 11) {
    await addFilm(); const url = new URL(page.url()).pathname;
    await logout(); await signup("ravi"); expect(await go(url) === 404, "private film is visible"); await go("/");
    await logout(); await login("asha"); await go("/movies/"); await see("My film");
    await page.locator(".badge.text-bg-success").first().scrollIntoViewIfNeeded();
  }
  if (part >= 12 && part !== 19) {
    await watch("The Quiet Ferry", "want", ""); await watch("The Cellar Whistler", "watched", "2");
    await watch("The Slow Robot", "watched", "4"); await watch("Laddoo Heist", "watched", "5");
  }
  if (part >= 13 && part !== 19) {
    if (part >= 15) { await pick(["scary"], "", "", ""); await pick(["exciting", "funny"], "", "te", "150"); }
    await go("/pick/"); await save(); await see("Choose a mood, genre, language or time first");
    await pick(["funny", "relaxing"], "comedy", "hi", "120");
    await see("Fits your mood: funny, relaxing"); await see("Comedy, as you asked"); await see("104 minutes, inside your limit of 120"); await notSee("Laddoo Heist");
    expect((await page.locator(".card a.fw-semibold").first().innerText()).includes("Umbrella"), "best film");
    if (part >= 14) await see("Demo mode");
    console.log("scores", (await page.locator(".score").allInnerTexts()).join(" "));
  }
  if (part === 15) { await go("/history/"); await see("Umbrella Inspector"); }
  if (part === 16) { await go("/watchlist/?status=want"); await see("Quiet Ferry"); await notSee("Slow Robot"); await go("/movies/?q=kolkata"); await see("Tramline Serenade"); await notSee("Umbrella"); await go("/movies/?mood=exciting&page=2"); expect((await page.getAttribute(".page-link", "href")).includes("mood=exciting"), "filter lost"); await go("/movies/?language=ta"); await see("Thunder Over Madurai"); await go("/movies/?mood=exciting"); }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("Hours watched"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/picks/"); await see("max_minutes"); await go("/api/watchlist/"); await see("watched"); await go("/api/movies/"); await see("HTTP 200 OK"); }
  if (part === 20) { await t.shot("dashboard"); await go("/history/"); await page.locator("td a").first().click(); await see("Films for you"); await t.shot("result"); }
});
