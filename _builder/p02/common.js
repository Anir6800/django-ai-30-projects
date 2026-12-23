// Shared browser helpers. Usage in shots.js: require("./common.js")(async (h) => { ... })
const { chromium } = require("playwright");
const path = require("path");
module.exports = (run) => (async () => {
  const [part, port, out] = [Number(process.argv[2]), process.argv[3], process.argv[4]];
  const base = `http://127.0.0.1:${port}`;
  const expect = (ok, what) => { if (!ok) throw new Error(`part ${part}: ${what}`); };
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 700 }, deviceScaleFactor: 1.5 });
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("response", (r) => { if (r.status() >= 500) errors.push(`${r.status()} ${r.url()}`); });
  const go = async (u) => { const r = await page.goto(base + u, { waitUntil: "networkidle" }); return r.status(); };
  const text = async () => (await page.locator("body").innerText()).replace(/\s+/g, " ");
  const see = async (t) => expect((await text()).includes(t) || (await page.content()).includes(t), `"${t}" is not on ${page.url()}`);
  const hidden = async (t) => expect(!(await page.content()).includes(t), `"${t}" should not be on ${page.url()}`);
  const save = async () => { await page.locator("main button[type=submit]").first().click(); await page.waitForLoadState("networkidle"); };
  const click = async (name) => { await page.locator("main").getByText(name, { exact: true }).first().click(); await page.waitForLoadState("networkidle"); };
  const signup = async (name) => {
    await go("/signup/");
    await page.fill("#id_username", name);
    await page.fill("#id_password1", "learn-django-42");
    await page.fill("#id_password2", "learn-django-42");
    await save(); await see(`Hi, ${name}`);
  };
  const logout = async () => { await page.click("text=Logout"); await page.waitForLoadState("networkidle"); };
  const login = async (name) => {
    await logout(); await go("/accounts/login/");
    await page.fill("#id_username", name); await page.fill("#id_password", "learn-django-42"); await save(); await see(`Hi, ${name}`);
  };
  const admin = async (model) => {
    await go("/admin/"); await page.fill("#id_username", "teacher"); await page.fill("#id_password", "learn-django-42");
    await page.click("input[type=submit]"); await go(`/admin/${model}/`);
  };
  const daysAgo = (n) => { const d = new Date(Date.now() + 5.5 * 3600e3 - n * 864e5); return d.toISOString().slice(0, 10); };
  // Every visible photo must really load.
  const photosLoad = async () => {
    const bad = await page.evaluate(() => [...document.images].filter((i) => !i.complete || !i.naturalWidth).map((i) => i.src));
    expect(bad.length === 0, `photo did not load: ${bad}`);
  };
  const extra = (name) => process.env.EXTRA ? page.screenshot({ path: `${process.env.EXTRA}/${name}.png` }) : null;
  const mobile = async (urls) => {
    await page.setViewportSize({ width: 390, height: 800 });
    for (const u of urls) {
      await go(u);
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= 391), `${u} is too wide on mobile`);
      await extra("mobile" + u.replace(/\W+/g, "-"));
    }
    await page.setViewportSize({ width: 1200, height: 700 });
  };
  const sample = (f) => path.join(process.env.PART_DIR, "samples", f);
  await run({ part, page, expect, go, see, hidden, save, click, signup, logout, login, admin, daysAgo, photosLoad, extra, mobile, sample,
    log: (...a) => console.log(`part ${part}`, ...a) });
  if (part === 5 || part === 19) {
    const term = require("fs").readFileSync(process.env.TERMINAL, "utf8").replace(/&/g, "&amp;").replace(/</g, "&lt;");
    await page.setContent(`<body style="margin:0;background:#0f172a;height:700px"><pre style="color:#e2e8f0;font:19px/1.55 'DejaVu Sans Mono',monospace;padding:36px;white-space:pre-wrap">${term}</pre></body>`);
  }
  expect(errors.length === 0, errors.join("; "));
  await photosLoad();
  await page.screenshot({ path: out });
  await browser.close();
  console.log(`part ${part} checked`);
})().catch((e) => { console.error("FAILED", e.message); process.exit(1); });
