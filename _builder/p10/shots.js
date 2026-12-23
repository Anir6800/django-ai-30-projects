// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
require("./kit.js")(["/", "/books/", "/books/1/", "/suggest/", "/reading/", "/dashboard/", "/history/"], async (t) => {
  const { part, page, go, see, notSee, save, signup, login, logout, expect } = t;
  const addBook = async () => {
    await go("/books/add/");
    await page.fill("#id_title", "My Village Stories"); await page.fill("#id_author", "Asha Sample");
    await page.selectOption("#id_genre", "family"); await page.check("input[value=warm]");
    await page.fill("#id_description", "Short stories about my grandmother and her mango trees.");
    await save(); await see("My Village Stories");
  };
  const rate = async (title, status, rating) => {
    await go(part >= 16 ? `/books/?q=${encodeURIComponent(title)}` : "/books/");
    await page.locator(".card", { has: page.locator("h2", { hasText: title }) }).first().locator("a").click();
    await page.selectOption("#id_status", status); await page.selectOption("#id_rating", rating); await page.click("text=Save to my list");
    await see("reading list is updated"); await see(title);
  };
  const suggest = async (moods) => {
    await go("/suggest/"); for (const m of moods) await page.check(`input[value=${m}]`);
    await save(); await page.waitForSelector(".score");
  };
  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("next favourite book"); }
  if (part === 6) { await t.admin("/admin/books/book/"); await see("24 books"); }
  if (part === 7) { expect(await go("/books/999/") === 404, "404"); await go("/books/"); await page.click("text=Read more >> nth=0"); await see("First published 1843"); await go("/books/"); await see("Treasure Island"); }
  if (part === 8) { await addBook(); await go("/books/add/"); }
  if (part === 9) {
    await go("/books/1/edit/"); expect(await page.isChecked("input[value=exciting]"), "moods not ticked");
    await page.fill("#id_description", "Too short"); await save(); await see("at least 30 characters");
    await go("/books/2/delete/"); await save(); await see("Book deleted.");
    await go("/books/1/edit/"); await save(); await see("Book updated.");
  }
  if (part === 10) {
    await go("/books/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login");
    await signup("asha"); await logout(); await login("asha"); await addBook(); await go("/books/");
  }
  if (part >= 11 && part !== 19) await signup("asha");
  if (part === 11) {
    await addBook(); const url = new URL(page.url()).pathname;
    await logout(); await signup("ravi"); expect(await go(url) === 404, "private book is visible"); await go("/");
    await logout(); await login("asha"); await go("/books/"); await see("My book");
    await page.locator(".badge.text-bg-success").first().scrollIntoViewIfNeeded();
  }
  if (part >= 12 && part !== 19) {
    await rate("The Jungle Book", "want", "");
    await rate("Little Women", "finished", "2"); await rate("Treasure Island", "finished", "4");
    await rate("The Adventures of Sherlock Holmes", "finished", "5");
  }
  if (part >= 13 && part !== 19) {
    if (part >= 15) { await suggest(["calm"]); await suggest(["funny", "warm"]); }
    await suggest(["exciting"]); await see("The Hound of the Baskervilles"); await see("also mystery"); await see("Fits your mood today");
    await notSee("Exciting like Treasure Island, also");
    expect((await page.locator(".card a.fw-semibold").first().innerText()).includes("Hound"), "best book");
    if (part >= 14) await see("Demo mode");
    console.log("score", await page.locator(".score").first().innerText());
  }
  if (part === 15) { await go("/history/"); await see("Baskervilles"); }
  if (part === 16) { await go("/reading/?status=want"); await see("Jungle Book"); await notSee("Little Women"); await go("/books/?q=doyle"); await see("Baskervilles"); await notSee("Dracula"); await go("/books/?mood=exciting&page=2"); expect((await page.getAttribute(".page-link", "href")).includes("mood=exciting"), "filter lost"); await go("/books/?mood=exciting"); }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("Average rating"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/suggestions/"); await see("note_source"); await go("/api/reading/"); await see("finished"); await go("/api/books/"); await see("HTTP 200 OK"); }
  if (part === 20) { await t.shot("dashboard"); await go("/history/"); await page.locator("td a").first().click(); await see("Why you may like"); await t.shot("result"); }
});
