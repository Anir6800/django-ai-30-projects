// Shared browser helpers. A failed check, a page error or a 500 answer stops the run.
const { chromium } = require("playwright");
const [part, port, out] = [Number(process.argv[2]), process.argv[3], process.argv[4]];
const base = `http://127.0.0.1:${port}`;
const expect = (ok, what) => { if (!ok) throw new Error(`part ${part}: ${what}`); };

module.exports = (run) => (async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 700 }, deviceScaleFactor: 1.5 });
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("response", (r) => { if (r.status() >= 500) errors.push(`${r.status()} ${r.url()}`); });
  const go = async (u) => { const r = await page.goto(base + u, { waitUntil: "networkidle" }); return r.status(); };
  const see = async (t) => expect((await page.content()).includes(t), `"${t}" is not on ${page.url()}`);
  const save = () => page.locator("main button[type=submit]").first().click();
  const signup = async (name) => {
    await go("/signup/");
    await page.fill("#id_username", name); await page.fill("#id_password1", "learn-django-42"); await page.fill("#id_password2", "learn-django-42");
    await save(); await see(`Hi, ${name}`);
  };
  const login = async (name) => {
    await page.click("text=Logout"); await go("/accounts/login/");
    await page.fill("#id_username", name); await page.fill("#id_password", "learn-django-42"); await save(); await see(`Hi, ${name}`);
  };
  const adminLogin = async (path, text) => {
    await go("/admin/"); await page.fill("#id_username", "teacher"); await page.fill("#id_password", "learn-django-42");
    await page.click("input[type=submit]"); await go(path); await see(text);
  };
  const extraShot = (name) => page.screenshot({ path: `${process.env.EXTRA}/${name}.png` });
  const mobile = async (urls) => {
    await page.setViewportSize({ width: 390, height: 800 });
    for (const u of urls) { await go(u); expect(await page.evaluate(() => document.documentElement.scrollWidth <= 391), `${u} is too wide on mobile`); }
    await page.setViewportSize({ width: 1200, height: 700 });
  };
  // Parts 1, 2, 3, 4, 10 and 11 have the same steps in every project.
  const common = async ({ headline, list, add, addRow }) => {
    if (part === 1) { await go("/"); await see("The install worked successfully"); }
    if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
    if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see(headline); }
    if (part === 10) {
      await go(add); expect(page.url().includes("/accounts/login/"), "guest not sent to login");
      await signup("asha"); await login("asha"); await addRow(); await go(list);
    }
    if (part >= 11 && part !== 19) await signup("asha");
    if (part === 11) {
      await addRow(); const url = new URL(page.url()).pathname;
      await page.click("text=Logout"); await signup("ravi"); expect(await go(url) === 404, "private row is visible"); await go("/");
      await login("asha"); await go(list);
    }
  };
  await run({ part, page, go, see, save, signup, login, adminLogin, extraShot, mobile, common, expect });
  if (part === 5 || part === 19) {
    const text = require("fs").readFileSync(process.env.TERMINAL, "utf8").replace(/&/g, "&amp;").replace(/</g, "&lt;");
    await page.setContent(`<body style="margin:0;background:#0f172a;height:700px"><pre style="color:#e2e8f0;font:19px/1.55 'DejaVu Sans Mono',monospace;padding:36px;white-space:pre-wrap">${text}</pre></body>`);
  }
  expect(errors.length === 0, errors.join("; "));
  await page.screenshot({ path: out });
  await browser.close();
  console.log(`part ${part} checked`);
})().catch((e) => { console.error("FAILED", e.message); process.exit(1); });
