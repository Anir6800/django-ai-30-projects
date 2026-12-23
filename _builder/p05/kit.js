// Shared browser helpers for shots.js. Usage: node shots.js <part> <port> <output.png>
const { chromium } = require("playwright");
const [part, port, out] = [Number(process.argv[2]), process.argv[3], process.argv[4]];
const base = `http://127.0.0.1:${port}`;
const PASSWORD = "learn-django-42";

module.exports = async (mobile, run) => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 700 }, deviceScaleFactor: 1.5 });
  const errors = [];
  const t = { part, page };
  t.expect = (ok, what) => { if (!ok) throw new Error(`part ${part}: ${what}`); };
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("response", (r) => { if (r.status() >= 500) errors.push(`${r.status()} ${r.url()}`); });
  t.go = async (u) => (await page.goto(base + u, { waitUntil: "networkidle" })).status();
  t.see = async (s) => t.expect((await page.locator("body").innerText()).toLowerCase().includes(s.toLowerCase()), `"${s}" is not on ${page.url()}`);
  t.notSee = async (s) => t.expect(!(await page.locator("body").innerText()).toLowerCase().includes(s.toLowerCase()), `"${s}" must not be on ${page.url()}`);
  t.save = () => page.locator("main button[type=submit]").first().click();
  t.logout = () => page.click("text=Logout");
  t.signup = async (name) => {
    await t.go("/signup/"); await page.fill("#id_username", name);
    await page.fill("#id_password1", PASSWORD); await page.fill("#id_password2", PASSWORD);
    await t.save(); await t.see(`Hi, ${name}`);
  };
  t.login = async (name) => {
    await t.go("/accounts/login/"); await page.fill("#id_username", name); await page.fill("#id_password", PASSWORD);
    await t.save(); await t.see(`Hi, ${name}`);
  };
  t.admin = async (url) => {
    await t.go("/admin/"); await page.fill("#id_username", "teacher"); await page.fill("#id_password", PASSWORD);
    await page.click("input[type=submit]"); await t.go(url);
  };
  t.shot = async (name) => { if (process.env.EXTRA) await page.screenshot({ path: `${process.env.EXTRA}/${name}.png` }); };
  try {
    await run(t);
    if (part === 20) {
      const back = page.url();
      await page.setViewportSize({ width: 390, height: 800 });
      for (const u of mobile) {
        await t.go(u); t.expect(await page.evaluate(() => document.documentElement.scrollWidth <= 391), `${u} is too wide on mobile`);
      }
      await page.setViewportSize({ width: 1200, height: 700 }); await page.goto(back, { waitUntil: "networkidle" });
    }
    if (part === 5 || part === 19) {
      const text = require("fs").readFileSync(process.env.TERMINAL, "utf8").replace(/&/g, "&amp;").replace(/</g, "&lt;");
      await page.setContent(`<body style="margin:0;background:#0f172a;height:700px"><pre style="color:#e2e8f0;font:19px/1.55 'DejaVu Sans Mono',monospace;padding:36px;white-space:pre-wrap">${text}</pre></body>`);
    }
    t.expect(errors.length === 0, errors.join("; "));
    await page.screenshot({ path: out });
    await browser.close();
    console.log(`part ${part} checked`);
  } catch (e) { console.error("FAILED", e.message); process.exit(1); }
};
