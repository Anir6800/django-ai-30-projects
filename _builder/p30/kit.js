// Shared browser-check helpers. Each project's shots.js gives its own settings and steps.
const { chromium } = require("playwright");
const [part, port, out] = [Number(process.argv[2]), process.argv[3], process.argv[4]];
const base = `http://127.0.0.1:${port}`;
const expect = (ok, what) => { if (!ok) throw new Error(`part ${part}: ${what}`); };
const PASSWORD = "learn-django-42";

module.exports = (cfg) => (async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 700 }, deviceScaleFactor: 1.5 });
  if (cfg.init) await page.addInitScript(cfg.init);
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("response", (r) => { if (r.status() >= 500) errors.push(`${r.status()} ${r.url()}`); });
  const go = async (u) => { const r = await page.goto(base + u, { waitUntil: "networkidle" }); return r.status(); };
  const see = async (t) => expect((await page.content()).includes(t), `"${t}" is not on ${page.url()}`);
  const save = () => page.locator("main button[type=submit]").first().click();
  const signup = async (name) => {
    await go("/signup/");
    await page.fill("#id_username", name);
    await page.fill("#id_password1", PASSWORD);
    await page.fill("#id_password2", PASSWORD);
    await save(); await see(`Hi, ${name}`);
  };
  const login = async (name) => {
    await go("/accounts/login/");
    await page.fill("#id_username", name); await page.fill("#id_password", PASSWORD); await save(); await see(`Hi, ${name}`);
  };
  const h = { page, part, go, see, save, signup, login, expect, dir: process.env.PART_DIR };
  const list = `/${cfg.es}/`, E = cfg.e[0].toUpperCase() + cfg.e.slice(1);
  const add = async () => { await go(`${list}add/`); await cfg.fill(h); await save(); await see(cfg.added); };

  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see(cfg.headline); }
  if (part === 6) {
    await go("/admin/"); await page.fill("#id_username", "teacher"); await page.fill("#id_password", PASSWORD);
    await page.click("input[type=submit]"); await go(cfg.admin[0]); await see(cfg.admin[1]);
  }
  if (part === 7) { expect(await go(`${list}999/`) === 404, "404"); await go(`${list}1/`); await see(cfg.detailText); await go(list); await see(cfg.listText); }
  if (part === 8) { await add(); await go(`${list}add/`); }
  if (part === 9) {
    await go(`${list}1/edit/`); await cfg.bad(h); await save(); await see(cfg.badError);
    await go(`${list}2/delete/`); await save(); await see(`${E} deleted.`);
    await go(`${list}1/edit/`); await save(); await see(`${E} updated.`);
  }
  if (part === 10) {
    await go(`${list}add/`); expect(page.url().includes("/accounts/login/"), "guest not sent to login");
    await signup("asha"); await page.click("text=Logout"); await login("asha"); await add(); await go(list);
  }
  if (part >= 11 && part !== 19) await signup("asha");
  if (part === 11) {
    await add(); const url = new URL(page.url()).pathname;
    await page.click("text=Logout"); await signup("ravi"); expect(await go(url) === 404, "private row is visible"); await go("/");
    await page.click("text=Logout"); await login("asha"); await go(list);
  }
  if (part >= 12 && part !== 19) await cfg.steps(h);
  if (part === 20 && process.env.EXTRA) {
    await go("/dashboard/"); await page.waitForTimeout(1200); await page.screenshot({ path: `${process.env.EXTRA}/dashboard.png` });
    await cfg.result(h); await page.screenshot({ path: `${process.env.EXTRA}/result.png` });
    await go("/"); await page.screenshot({ path: `${process.env.EXTRA}/home.png` });
    await page.setViewportSize({ width: 390, height: 800 });
    for (const u of ["/", "/dashboard/", list, ...cfg.mobile]) {
      expect(await go(u) === 200, `${u} does not open`);
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= 391), `${u} is too wide on mobile`);
    }
    await page.setViewportSize({ width: 1200, height: 700 }); await cfg.result(h);
  }
  if (part === 5 || part === 19) {
    const text = require("fs").readFileSync(process.env.TERMINAL, "utf8").replace(/&/g, "&amp;").replace(/</g, "&lt;");
    await page.setContent(`<body style="margin:0;background:#0f172a;height:700px"><pre style="color:#e2e8f0;font:19px/1.55 'DejaVu Sans Mono',monospace;padding:36px;white-space:pre-wrap">${text}</pre></body>`);
  }
  expect(errors.length === 0, errors.join("; "));
  await page.screenshot({ path: out });
  await browser.close();
  console.log(`part ${part} checked`);
})().catch((e) => { console.error("FAILED", e.message); process.exit(1); });
