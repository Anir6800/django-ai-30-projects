// Helpers for shots.js: opens a browser, runs the steps of one part and saves the screenshot.
const { chromium } = require("playwright");
const PASS = "learn-django-42";

module.exports = async function run(steps, options) {
  const [part, port, out] = [Number(process.argv[2]), process.argv[3], process.argv[4]];
  const base = `http://127.0.0.1:${port}`;
  const expect = (ok, what) => { if (!ok) throw new Error(`part ${part}: ${what}`); };
  try {
    const browser = await chromium.launch();
    const context = await browser.newContext({ viewport: { width: 1200, height: 700 }, deviceScaleFactor: 1.5, ...options.context });
    const page = await context.newPage();
    page.setDefaultTimeout(15000);
    const errors = [];
    page.on("pageerror", (e) => errors.push(String(e)));
    page.on("response", (r) => { if (r.url().startsWith(base) && r.status() >= 500) errors.push(`${r.status()} ${r.url()}`); });
    // Map pictures are optional. When OpenStreetMap cannot be reached the page must still work.
    await page.route("**/tile.openstreetmap.org/**", async (route) => {
      if (process.env.NO_TILES) return route.abort();
      try {
        const r = await route.fetch({ timeout: 6000 });
        return r.ok() ? await route.fulfill({ response: r }) : await route.abort();
      } catch { return route.abort().catch(() => {}); }
    });
    const t = {
      part, page, expect, PASS, base,
      go: async (u) => (await page.goto(base + u, { waitUntil: "networkidle" })).status(),
      see: async (x) => expect((await page.content()).includes(x), `"${x}" is not on ${page.url()}`),
      hide: async (x) => expect(!(await page.content()).includes(x), `"${x}" must not be on ${page.url()}`),
      save: async () => { await page.locator("main form[method=post] button[type=submit]").first().click(); await page.waitForLoadState("networkidle"); },
      path: () => new URL(page.url()).pathname,
      logout: () => page.click("text=Logout"),
      pins: async (n) => { await page.waitForSelector(".pin"); const c = await page.locator(".pin").count(); expect(c === n, `${c} pins on the map, not ${n}`); },
      signup: async (name) => {
        await t.go("/signup/"); await page.fill("#id_username", name);
        await page.fill("#id_password1", PASS); await page.fill("#id_password2", PASS);
        await t.save(); await t.see(`Hi, ${name}`);
      },
      login: async (name) => {
        await t.go("/accounts/login/"); await page.fill("#id_username", name); await page.fill("#id_password", PASS);
        await t.save(); await t.see(`Hi, ${name}`);
      },
      admin: async (path, text) => {
        await t.go("/admin/"); await page.fill("#id_username", "teacher"); await page.fill("#id_password", PASS);
        await page.click("input[type=submit]"); await t.go(path); await t.see(text);
      },
      extra: async (name) => { if (process.env.EXTRA) await page.screenshot({ path: `${process.env.EXTRA}/${name}.png` }); },
      mobile: async (urls) => {
        await page.setViewportSize({ width: 390, height: 800 });
        for (const u of urls) {
          expect(await t.go(u) === 200, `${u} did not open`);
          expect(await page.evaluate(() => document.documentElement.scrollWidth <= 391), `${u} is too wide on mobile`);
        }
        await t.extra("mobile"); await page.setViewportSize({ width: 1200, height: 700 });
      },
    };
    await steps(t);
    if (part === 5 || part === 19) {
      const text = require("fs").readFileSync(process.env.TERMINAL, "utf8").replace(/&/g, "&amp;").replace(/</g, "&lt;");
      await page.setContent(`<body style="margin:0;background:#0f172a;height:700px"><pre style="color:#e2e8f0;font:19px/1.55 'DejaVu Sans Mono',monospace;padding:36px;white-space:pre-wrap">${text}</pre></body>`);
    }
    expect(errors.length === 0, errors.join("; "));
    await page.screenshot({ path: out });
    await browser.close();
    console.log(`part ${part} checked`);
  } catch (e) { console.error("FAILED", e.message); process.exit(1); }
};
