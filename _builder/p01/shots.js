// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
const { chromium } = require("playwright");
const path = require("path");
const [part, port, out] = [Number(process.argv[2]), process.argv[3], process.argv[4]];
const base = `http://127.0.0.1:${port}`;
const pdf = path.join(process.env.PART_DIR, "samples/sample_resume.pdf");
const expect = (ok, what) => { if (!ok) throw new Error(`part ${part}: ${what}`); };

(async () => {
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
    await page.fill("#id_username", name);
    await page.fill("#id_password1", "learn-django-42");
    await page.fill("#id_password2", "learn-django-42");
    await save(); await see(`Hi, ${name}`);
  };
  const addJob = async () => {
    await go("/jobs/add/");
    await page.fill("#id_title", "Junior Python Developer");
    await page.fill("#id_company", "My College Lab");
    await page.fill("#id_description", "We need Python, Django, SQL and Git for a small college project team.");
    await save(); await see("Junior Python Developer");
  };
  const upload = async () => {
    await go("/resumes/upload/");
    await page.fill("#id_title", "My fresher resume");
    await page.setInputFiles("#id_file", pdf);
    await save(); await see("Library Fine Calculator");
  };
  const analyze = async (i) => {
    await go("/analyze/");
    await page.selectOption("#id_resume", { index: 1 });
    await page.selectOption("#id_job", { index: i });
    await save(); await see("Match score");
  };

  if (part === 1) { await go("/"); await see("The install worked successfully"); }
  if (part === 2) { await go("/about/"); await see("About"); await go("/"); }
  if (part === 3 || part === 4) { expect(await go("/about/") === 200, "about"); await go("/"); await see("missing from your resume"); }
  if (part === 6) {
    await go("/admin/"); await page.fill("#id_username", "teacher"); await page.fill("#id_password", "learn-django-42");
    await page.click("input[type=submit]"); await go("/admin/analyzer/skill/"); await see("41 skills");
  }
  if (part === 7) { expect(await go("/jobs/999/") === 404, "404"); await go("/jobs/"); await see("Full Stack Developer"); }
  if (part === 8) { await addJob(); await go("/jobs/add/"); }
  if (part === 9) {
    await go("/jobs/1/edit/"); await page.fill("#id_description", "Too short"); await save(); await see("at least 50 characters");
    await go("/jobs/2/delete/"); await save(); await see("Job deleted.");
    await go("/jobs/1/edit/"); await save(); await see("Job updated.");
  }
  if (part === 10) {
    await go("/jobs/add/"); expect(page.url().includes("/accounts/login/"), "guest not sent to login");
    await signup("asha"); await page.click("text=Logout"); await go("/accounts/login/");
    await page.fill("#id_username", "asha"); await page.fill("#id_password", "learn-django-42"); await save();
    await see("Hi, asha"); await addJob(); await go("/jobs/");
  }
  if (part >= 11 && part !== 19) await signup("asha");
  if (part === 11) {
    await addJob(); const url = new URL(page.url()).pathname;
    await page.click("text=Logout"); await signup("ravi"); expect(await go(url) === 404, "private job is visible"); await go("/");
    await page.click("text=Logout"); await go("/accounts/login/");
    await page.fill("#id_username", "asha"); await page.fill("#id_password", "learn-django-42"); await save(); await go("/jobs/");
  }
  if (part >= 12 && part !== 19) await upload();
  if (part >= 13 && part !== 19) {
    // The list is newest first, so the last job is "Python Django Developer".
    for (const i of part >= 15 ? [2, 3, 1, 4, 5] : [5]) await analyze(i);
    if (part >= 14) await see("Demo answer");
    console.log(`part ${part} score`, (await page.locator(".fs-4").innerText()));
  }
  if (part === 15) await go("/history/");
  if (part === 16) { await go("/history/?level=high"); await go("/jobs/?q=python&page=1"); await see("Search"); }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("Average score"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/analyses/"); await see("advice_source"); await go("/api/jobs/"); await see("HTTP 200 OK"); }
  if (part === 20 && process.env.EXTRA) {
    await page.screenshot({ path: `${process.env.EXTRA}/dashboard.png` });
    await go("/history/"); await page.locator("td a").first().click(); await see("Learning plan");
    await page.screenshot({ path: `${process.env.EXTRA}/result.png` });
    await go("/"); await page.screenshot({ path: `${process.env.EXTRA}/home.png` });
    await page.setViewportSize({ width: 390, height: 800 });
    for (const u of ["/", "/jobs/", "/dashboard/", "/history/"]) {
      await go(u);
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= 391), `${u} is too wide on mobile`);
    }
    await page.setViewportSize({ width: 1200, height: 700 }); await go("/history/"); await page.locator("td a").first().click();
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
