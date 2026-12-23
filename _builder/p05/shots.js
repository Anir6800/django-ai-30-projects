// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
require("./kit.js")(["/", "/recipes/", "/find/", "/kitchen/", "/dashboard/", "/history/"], async (t) => {
  const { part, page, go, see, notSee, save, signup, login, logout, expect } = t;
  const addRecipe = async () => {
    await go("/recipes/add/");
    await page.fill("#id_title", "Tomato Rice");
    await page.selectOption("#id_diet", "vegan");
    await page.fill("#id_ingredients", "rice - 1 cup\ntomato - 2\nonion - 1\noil - 1 tbsp\nsalt");
    await page.fill("#id_steps", "Cook the rice.\nCook onion and tomato in oil.\nMix everything.");
    await save(); await see("Tomato Rice");
  };
  const find = async (text) => {
    await go("/find/"); await page.fill("#id_ingredients", text); await save(); await see("Hidden for you");
  };
  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("food you already have"); }
  if (part === 6) { await t.admin("/admin/recipes/ingredient/"); await see("60 ingredients"); }
  if (part === 7) { expect(await go("/recipes/999/") === 404, "404"); await go("/recipes/"); await see("Veg Hakka Noodles"); await page.click("text=Read more >> nth=1"); await see("Steps"); await go("/recipes/"); }
  if (part === 8) { await addRecipe(); await go("/recipes/add/"); }
  if (part === 9) {
    await go("/recipes/1/edit/"); await page.fill("#id_ingredients", "rice"); await save(); await see("at least 2 ingredients");
    await go("/recipes/2/delete/"); await save(); await see("Recipe deleted.");
    await go("/recipes/1/edit/"); await save(); await see("Recipe updated.");
  }
  if (part === 10) {
    await go("/recipes/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login");
    await signup("asha"); await logout(); await login("asha"); await addRecipe(); await go("/recipes/");
  }
  if (part >= 11 && part !== 19) await signup("asha");
  if (part === 11) {
    await addRecipe(); const url = new URL(page.url()).pathname;
    await logout(); await signup("ravi"); expect(await go(url) === 404, "private recipe is visible"); await go("/");
    await logout(); await login("asha"); await go("/recipes/"); await see("My recipe");
    await page.locator(".badge.text-bg-success").first().scrollIntoViewIfNeeded();
  }
  if (part >= 12 && part !== 19) {
    await go("/kitchen/"); await page.selectOption("#id_diet", "veg"); await page.check("input[value=peanut]");
    await save(); await see("settings are saved"); expect(await page.isChecked("input[value=peanut]"), "allergy not saved");
  }
  if (part >= 13 && part !== 19) {
    const texts = ["rice, onion", "besan, onion, tomato, green chilli, turmeric, coriander", "paneer, tomato, magic", "rice, onions, carrot, peas, dahi"];
    for (const x of part >= 15 ? texts : texts.slice(-1)) await find(x);
    await see("Vegetable Pulao"); await notSee("Lemon Rice"); expect((await page.locator(".score").first().innerText()) === "67%", "score");
    if (part >= 14) await see("Demo mode");
    if (part === 14) await page.locator("text=New idea").scrollIntoViewIfNeeded().then(() => page.evaluate(() => scrollTo(0, document.body.scrollHeight)));
  }
  if (part === 15) { await go("/history/"); await see("Vegetable Pulao"); }
  if (part === 16) { await go("/history/?level=high"); await go("/recipes/?q=onion&page=2"); expect((await page.getAttribute(".page-link", "href")).includes("q=onion"), "search lost"); await go("/recipes/?q=onion"); await see("Search"); }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("Average best match"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/searches/"); await see("idea_source"); await go("/api/recipes/"); await see("HTTP 200 OK"); }
  if (part === 20) {
    await t.shot("dashboard"); await go("/history/"); await page.locator("td a").first().click(); await see("New idea"); await t.shot("result");
  }
});
