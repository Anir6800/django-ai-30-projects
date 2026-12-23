require("./common.js")(async ({ follow, part, page, expect, go, see, hidden, save, click, signup, logout, login, admin, photosLoad, extra, mobile, sample, log }) => {
  const add = async (title = "My college bicycle", category = "Bicycles", v = ["good", 2, 10000, 5600, "Thane"], photos = ["bicycle.jpg"]) => {
    await go("/products/add/"); await page.fill("#id_title", title); await page.selectOption("#id_category", { label: category }); await page.selectOption("#id_condition", v[0]);
    await page.fill("#id_age_years", String(v[1])); await page.fill("#id_original_price", String(v[2])); await page.fill("#id_price", String(v[3])); await page.fill("#id_area", v[4]);
    await page.fill("#id_description", "New tyres since June. The bell and the lock are included."); await page.fill("#id_contact", "90000 00001"); await save();
    if (part >= 12) { await see("Now add some photos"); const u = new URL(page.url()).pathname; for (const p of photos) { await page.setInputFiles("#id_photo", sample(p)); await save(); await see("Photo added."); } await go(u.replace("photos/", "")); }
    await see(title); await see("Back to products"); await hidden("90000 00001"); return new URL(page.url()).pathname;
  };
  const answer = (name) => follow(page.locator(`button[value=${name}]`));
  const offer = async (url, amount) => { await go(url); await click("Make an offer"); await page.fill("#id_amount", String(amount)); await save(); await see("Hidden until an offer is accepted"); return new URL(page.url()).pathname; };
  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("Buy and sell used things"); }
  if (part === 6) { await admin("market/product"); await see("20 products"); }
  if (part === 7) { expect(await go("/products/999/") === 404, "404"); await go("/products/1/"); await see("Rs 7,500"); await go("/products/"); await see("Folding chair"); }
  if (part === 8) { await go("/products/add/"); await add(); await go("/products/add/"); }
  if (part === 9) {
    await go("/products/1/edit/"); await page.fill("#id_price", "99999"); await save(); await see("cannot cost more than a new one");
    await go("/products/2/delete/"); await save(); await see("Product deleted."); await go("/products/1/edit/"); await save(); await see("Product updated.");
  }
  if (part === 10) { await go("/products/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login"); await signup("asha"); await login("asha"); await add(); await go("/products/"); }
  if (part >= 11 && part !== 19) await signup("asha");
  if (part === 11) { const u = await add(); await logout(); await signup("ravi"); await go(u); await see("Seller: asha"); await hidden("Delete"); expect(await go(u + "edit/") === 404, "edit open to others"); await go("/"); await login("asha"); await go("/products/"); await see("My product"); }
  if (part === 12) {
    const u = await add(undefined, undefined, undefined, ["bicycle.jpg", "chair.jpg"]); await photosLoad(); await go(u + "photos/");
    await page.setInputFiles("#id_photo", { name: "fake.jpg", mimeType: "image/jpeg", buffer: Buffer.from("no") }); await save(); await see("Upload a valid image");
    await logout(); await signup("ravi"); expect(await go(u + "photos/") === 404, "photos page open to others"); await go("/"); await login("asha"); await go("/products/"); await photosLoad();
  }
  if (part === 13) {
    for (const [i, n] of [[1, 1], [9, 1], [10, 1], [11, 0]]) { await go(`/products/${i}/`); log((await page.locator(".alert").first().innerText()).replace(/\s+/g, " ")); await click("Add to compare"); await see(n ? "Compare products" : "You can compare 3 products"); }
    await photosLoad(); await go("/products/9/"); await see("Fair price"); await see("Remove from compare"); await go("/compare/");
  }
  if (part === 14) { const u = await add(); await click("Write a description for me"); await see("Demo mode"); log(await page.inputValue("#id_description")); await page.screenshot({ path: `${process.env.EXTRA}/describe.png` }); await save(); await see("Product updated."); await go(u); await see("Pick up in Thane"); await click("Write a description for me"); }
  if (part >= 15 && part !== 19) {
    const a = await add(), b = await add("Chair for a small room", "Furniture", ["good", 2, 2500, 1300, "Vashi"], ["chair.jpg"]);
    await logout(); await signup("ravi");
    const c = await add("Laptop for students", "Laptops", ["good", 2, 50000, 29000, "Dadar"], ["laptop.jpg"]);
    await go(a); await click("Make an offer"); await page.fill("#id_amount", "9999"); await save(); await see("between Rs 1 and Rs 5600");
    const oa = await offer(a, 4800), ob = await offer(b, 1000);
    await login("asha"); await go(ob); await page.fill("#id_amount", "1200"); await answer("counter"); await see("Waiting for an answer from ravi");
    const oc = await offer(c, 25000); await login("ravi"); await go(ob); await answer("accept"); await see("90000 00001"); await click("Go to practice payment"); await see("This is not a real payment"); await extra("pay"); await save(); await see("Receipt number");
    await go(oc); await page.fill("#id_amount", "27500"); await answer("counter"); await logout(); await signup("meena"); expect(await go(ob) === 404, "third user sees offer"); await go("/");
    await login("asha"); await go("/offers/"); await see("Your turn"); await extra("offers"); await go(oc); await photosLoad();
    if (part === 16) { await go("/offers/?status=paid"); await see("Chair for a small room"); await hidden("Laptop for students"); await go("/products/?q=dadar"); await see("Laptop for students"); await hidden("Red city bicycle"); await go("/products/?max_price=700&sort=price"); await see("Folding chair"); await hidden("Python books"); await go("/products/"); await hidden("Chair for a small room"); await photosLoad(); }
    if (part === 17 || part === 20) { await go("/dashboard/"); await see("Sold for (practice)"); await page.waitForTimeout(1200); }
    if (part === 18) { await go("/api/offers/"); await see("history"); await go("/api/products/"); await see("fair_price"); await hidden("90000 00001"); }
    if (part === 20) {
      await extra("dashboard"); await go("/products/9/"); await click("Add to compare"); await go("/products/10/"); await click("Add to compare"); await go(a); await click("Add to compare"); await photosLoad(); await extra("compare");
      await go(a); await photosLoad(); await extra("result"); await go("/products/"); await photosLoad(); await extra("products");
      await mobile(["/", "/products/", a, "/compare/", "/offers/", oc, "/dashboard/", "/products/mine/"]); await go(a); await photosLoad();
    }
  }
});
