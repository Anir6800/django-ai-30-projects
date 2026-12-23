// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
require("./kit.js")(["/", "/recipes/", "/plan/", "/shopping/", "/dashboard/"], async (t) => {
  const { part, page, go, see, save, signup, login, logout, expect } = t;
  const rows = [["2", "piece", "tomato"], ["1", "cup", "rice"], ["1", "tbsp", "oil"]];
  const addRecipe = async () => {
    await go("/recipes/add/");
    await page.fill("#id_title", "Tomato Rice");
    await page.fill("#id_steps", "Cook the rice.\nCook tomatoes in oil.\nMix everything well.");
    await save(); await see("Tomato Rice");
  };
  const plan = async (dish, servings, day) => {
    await go("/plan/");
    await page.fill("#id_date", await page.locator("[data-date]").nth(day).getAttribute("data-date"));
    await page.selectOption("#id_recipe", { label: dish }); await page.fill("#id_servings", String(servings));
    await save(); await see(`${dish} for ${servings}`);
  };
  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("shopping list in one place"); }
  if (part === 6) { await t.admin("/admin/notebook/recipe/"); await see("10 recipes"); }
  if (part === 7) { expect(await go("/recipes/999/") === 404, "404"); await go("/recipes/"); await page.click("text=Read more >> nth=0"); await see("250 g"); await go("/recipes/"); await see("Mango Lassi"); }
  if (part === 8) { await addRecipe(); await go("/recipes/add/"); }
  if (part === 9) {
    await go("/recipes/1/edit/"); await page.fill("#id_servings", "0"); await save(); await see("from 1 to 50");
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
    await addRecipe();
    for (let i = 0; i < rows.length; i++) {
      await page.fill(`#id_ingredients-${i}-amount`, rows[i][0]); await page.selectOption(`#id_ingredients-${i}-unit`, rows[i][1]);
      await page.fill(`#id_ingredients-${i}-name`, rows[i][2]);
    }
    await save(); await see("tomato: 2 piece");
    if (part === 12) { await page.click("text=Edit ingredients"); await see("Empty rows are ignored"); }
  }
  if (part >= 13 && part !== 19) {
    await plan("Vegetable Pulao", 6, 0); await plan("Lemon Rice", 4, 2); await see("5 cup (1200 ml)");
    await plan("Dal Tadka", 4, 4);
    if (part === 14) { await page.click("text=Suggest a meal"); await see("Demo mode"); await see("from your notebook"); }
  }
  if (part >= 15 && part !== 19) {
    await page.click("text=Save this list"); await see("Save ticks");
    for (const i of [0, 1, 3]) await page.locator("input[name=done]").nth(i).check();
    await page.click("text=Save ticks"); await see("Ticks saved"); expect(await page.locator("input[name=done]:checked").count() === 3, "ticks");
    await t.shot("list");
  }
  if (part >= 17 && part !== 19) {
    for (const [dish, day] of [["Vegetable Pulao", 5], ["Kanda Poha", 6]]) await plan(dish, 4, day);
    await go("/plan/"); await page.click("text=Save this list"); await see("Save ticks");
  }
  if (part === 16) { await go("/shopping/?status=finished"); await see("No lists found"); await go("/recipes/?q=onion&page=2"); expect((await page.getAttribute(".page-link", "href")).includes("q=onion"), "search lost"); await go("/recipes/?q=onion"); await see("Dal Tadka"); }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("Planned meals"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/plan/"); await see("servings"); await go("/api/shopping/"); await see("finished"); await go("/api/recipes/"); await see("HTTP 200 OK"); }
  if (part === 20) { await t.shot("dashboard"); await go("/plan/"); await see("5 cup"); await t.shot("result"); }
});
