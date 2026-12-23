// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
// Every check uses the sample weather, so no internet is needed.
require("./kit.js")(["/", "/items/", "/items/1/", "/weather/?city=7&source=sample", "/wear/", "/dashboard/", "/history/", "/history/1/"], async (t) => {
  const { part, page, go, see, notSee, save, signup, login, logout, expect } = t;
  const addItem = async (name = "My Lucky Kurta", kind = "top") => {
    await go("/items/add/");
    await page.fill("#id_name", name); await page.selectOption("#id_kind", kind);
    await page.selectOption("#id_colour", "green"); await page.selectOption("#id_warmth", "1"); await page.check("input[value=festival]");
    await save(); await see(name);
  };
  const plan = async (city, occasion, mine = false) => {
    await go("/wear/"); await page.selectOption("#id_city", { label: city }); await page.selectOption("#id_occasion", occasion);
    if (part >= 14) await page.selectOption("#id_source", "sample");
    if (mine) await page.check("#id_only_mine");
    await save(); await see("Sample weather, not real");
  };
  const best = async () => (await page.locator(".card", { has: page.locator("h2", { hasText: /^Outfit 1$/ }) }).last().innerText());
  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("What should I wear today"); }
  if (part === 6) { await t.admin("/admin/outfits/clothingitem/"); await see("25 clothing items"); }
  if (part === 7) { expect(await go("/items/999/") === 404, "404"); await go("/items/"); await page.click("text=Read more >> nth=0"); await see("Rain-safe"); await go("/items/"); await see("Black Umbrella"); }
  if (part === 8) { await addItem(); await go("/items/add/"); }
  if (part === 9) {
    await go("/items/1/edit/"); expect(await page.isChecked("input[value=sport]"), "occasions not ticked");
    await page.fill("#id_name", "Hi"); await save(); await see("write a clear name");
    await go("/items/2/delete/"); await save(); await see("Item deleted.");
    await go("/items/1/edit/"); await save(); await see("Item updated.");
  }
  if (part === 10) {
    await go("/items/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login");
    await signup("asha"); await logout(); await login("asha"); await addItem(); await go("/items/");
  }
  if (part >= 11 && part !== 19) { await signup("asha"); await addItem(); }
  if (part === 11) {
    const url = new URL(page.url()).pathname;
    await logout(); await signup("ravi"); expect(await go(url) === 404, "private item is visible"); await go("/");
    await logout(); await login("asha"); await go("/items/"); await see("My item");
    await page.locator(".badge.text-bg-success").first().scrollIntoViewIfNeeded();
  }
  if (part >= 12 && part !== 19) {
    const extra = part >= 14 ? "&source=sample" : "";
    await go(`/weather/?city=8${extra}`); await see("Wear warm layers");
    await go(`/weather/?city=7${extra}`); await see("27°C"); await see("80%"); await see("take an umbrella"); await see("Sample weather, not real");
  }
  if (part >= 13 && part !== 19) {
    await plan("Mumbai", "festival", true); await see("Not enough clothes");
    await plan("Shimla", "college"); expect((await best()).includes("Black Winter Coat"), "no coat in Shimla");
    await plan("Jaipur", "sport"); expect(!(await best()).includes("Coat"), "coat in Jaipur");
    await plan("Mumbai", "office"); const text = await best();
    expect(text.includes("Rain Boots") && text.includes("Umbrella"), "no rain clothes in Mumbai");
    await see("Right warmth for 27 degrees"); if (part >= 14) { await see("Demo mode"); await see("dry pair of socks"); }
    console.log("scores", (await page.locator(".score").allInnerTexts()).join(" "), text.replace(/\n/g, " / "));
  }
  if (part === 15) { await go("/history/"); await see("Office in Mumbai"); await see("College in Shimla"); }
  if (part === 16) { await go("/items/?whose=mine"); await see("My Lucky Kurta"); await notSee("Black Umbrella"); await go("/items/?q=blue"); expect(await page.locator("main .card h2").count() === 4, "blue items"); await go("/items/?kind=shoes"); await see("Rain Boots"); await notSee("Umbrella"); await go("/items/?occasion=college&page=2"); expect((await page.getAttribute(".page-link", "href")).includes("occasion=college"), "filter lost"); await go("/items/?occasion=college"); }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("Average best score"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/plans/"); await see("tip_source"); await go("/api/cities/"); await see("Shimla"); await go("/api/items/"); await see("HTTP 200 OK"); }
  if (part === 20) { await t.shot("dashboard"); await go("/history/"); await page.locator("td a").first().click(); await see("Style tip"); await t.shot("result"); }
});
