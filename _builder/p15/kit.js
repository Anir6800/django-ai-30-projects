// Shared browser helpers for shots.js. Uses the app like a student; any problem stops the check.
const { chromium } = require("playwright");
const [part, port, out] = [Number(process.argv[2]), process.argv[3], process.argv[4]];
const base = `http://127.0.0.1:${port}`;
const PASSWORD = "learn-django-42";
const expect = (ok, what) => { if (!ok) throw new Error(`part ${part}: ${what}`); };

module.exports = (steps) => (async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 700 }, deviceScaleFactor: 1.5 });
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("response", (r) => { if (r.status() >= 500) errors.push(`${r.status()} ${r.url()}`); });
  const go = async (u) => (await page.goto(base + u, { waitUntil: "networkidle" })).status();
  const see = async (t) => expect((await page.content()).includes(t), `"${t}" is not on ${page.url()}`);
  const hidden = async (t) => expect(!(await page.content()).includes(t), `"${t}" must not be on ${page.url()}`);
  const save = async () => { await page.locator("main button[type=submit]").first().click(); await page.waitForLoadState("networkidle"); };
  const press = async (t) => { await page.locator("main").getByRole("button", { name: t }).first().click(); await page.waitForLoadState("networkidle"); };
  const follow = async (t) => { await page.locator("main").getByRole("link", { name: t }).first().click(); await page.waitForLoadState("networkidle"); };
  const check = async (field, ...labels) => { for (const l of labels) await page.locator(`#id_${field}`).getByText(l, { exact: true }).click(); };
  const logout = async () => { await page.click("nav >> text=Logout"); await page.waitForLoadState("networkidle"); };
  const signup = async (name) => {
    await go("/signup/");
    await page.fill("#id_username", name);
    await page.fill("#id_password1", PASSWORD); await page.fill("#id_password2", PASSWORD);
    await save(); await see(`Hi, ${name}`);
  };
  const login = async (name) => {
    await go("/accounts/login/");
    await page.fill("#id_username", name); await page.fill("#id_password", PASSWORD);
    await save(); await see(`Hi, ${name}`);
  };
  const admin = async (path) => {
    await go("/admin/"); await page.fill("#id_username", "teacher"); await page.fill("#id_password", PASSWORD);
    await page.click("input[type=submit]"); await go(path);
  };
  const shot = (name) => page.screenshot({ path: `${process.env.EXTRA}/${name}.png` });
  const mobile = async (urls) => {
    await page.setViewportSize({ width: 390, height: 800 });
    for (const u of urls) { await go(u); expect(await page.evaluate(() => document.documentElement.scrollWidth <= 391), `${u} is too wide on mobile`); }
    await page.setViewportSize({ width: 1200, height: 700 });
  };
  await steps({ part, page, go, see, hidden, save, press, follow, check, logout, signup, login, admin, expect, shot, mobile, url: () => new URL(page.url()).pathname });
  if (part === 5 || part === 19) {
    const text = require("fs").readFileSync(process.env.TERMINAL, "utf8").replace(/&/g, "&amp;").replace(/</g, "&lt;");
    await page.setContent(`<body style="margin:0;background:#0f172a;height:700px"><pre style="color:#e2e8f0;font:19px/1.55 'DejaVu Sans Mono',monospace;padding:36px;white-space:pre-wrap">${text}</pre></body>`);
  }
  expect(errors.length === 0, errors.join("; "));
  await page.screenshot({ path: out });
  await browser.close();
  console.log(`part ${part} checked`);
})().catch((e) => { console.error("FAILED", e.message); process.exit(1); });
