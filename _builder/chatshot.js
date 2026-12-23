// Usage: node chatshot.js <port without key> <port with fake Gemini> <output.png>. Checks the AI chat of part 21.
const { chromium } = require("playwright");
const [a, b, out] = [`http://127.0.0.1:${process.argv[2]}`, `http://127.0.0.1:${process.argv[3]}`, process.argv[4]];
const expect = (ok, what) => { if (!ok) throw new Error(`part 21: ${what}`); };
(async () => {
  const browser = await chromium.launch(); const errors = [];
  const open = async (base, name) => {
    const page = await browser.newPage({ viewport: { width: 1200, height: 700 }, deviceScaleFactor: 1.5 });
    page.on("pageerror", (e) => errors.push(String(e)));
    page.on("response", (r) => { if (r.status() >= 500 && !r.url().includes("/chat/send/")) errors.push(`${r.status()} ${r.url()}`); });
    await page.goto(base + "/", { waitUntil: "networkidle" }); await page.click("#chat-button");
    expect((await page.locator("#chat-panel").innerText()).includes("log in"), "guest message");
    await page.goto(base + "/signup/"); await page.fill("#id_username", name);
    await page.fill("#id_password1", "learn-django-42"); await page.fill("#id_password2", "learn-django-42");
    await page.locator("main button[type=submit]").first().click(); await page.waitForLoadState("networkidle");
    expect((await page.content()).includes(`Hi, ${name}`), "sign up failed");
    return page;
  };
  const p = await open(b, "ravi"); await p.goto(b + "/"); await p.click("#chat-button");
  const last = () => p.locator(".bubble:not(.waiting)").last().innerText();
  const ask = async (q) => {
    const n = await p.locator(".bubble:not(.waiting)").count();
    await p.fill("#chat-form [name=question]", q); await p.click("#chat-form [type=submit]");
    await p.waitForFunction((k) => document.querySelectorAll(".bubble:not(.waiting)").length >= k, n + 2);
  };
  await p.waitForFunction(() => document.getElementById("chat-left").textContent.includes("20"));
  await p.locator("#chat-ideas button").first().click(); expect(await p.inputValue("#chat-form [name=question]"), "idea button");
  await ask("Hello"); expect((await last()).includes("turns=1 data=False <b>plain</b>"), "first answer: " + await last());
  await p.check("#chat-form [name=share]"); await ask("Again"); expect((await last()).includes("turns=3 data=True"), "memory or data: " + await last());
  await ask("break it"); expect((await last()).includes("try again"), "error text"); expect((await p.locator("#chat-left").innerText()).includes("17"), "limit");
  await p.reload({ waitUntil: "networkidle" }); await p.click("#chat-button"); await p.waitForSelector(".bubble.ai");
  expect(await p.locator(".bubble").count() === 4, "history"); await p.screenshot({ path: out.replace(".png", "-fake.png").replace(/^.*\//, (process.env.EXTRA || "/tmp") + "/") });
  await p.click("#chat-clear"); await p.waitForFunction(() => !document.querySelector(".bubble"));
  await p.setViewportSize({ width: 390, height: 750 });
  for (const u of ["/", "/how-we-use-ai/"]) {
    await p.goto(b + u); await p.click("#chat-button");
    expect(await p.evaluate(() => document.documentElement.scrollWidth <= 391), u + " too wide on mobile");
    const box = await p.locator("#chat-panel").boundingBox(); expect(box.x >= 0 && box.y >= 0 && box.x + box.width <= 390, "panel outside the screen");
    await p.locator("#chat-form [type=submit]").click({ trial: true });
  }
  const s = await open(a, "asha"); await s.goto(a + "/how-we-use-ai/", { waitUntil: "networkidle" }); await s.click("#chat-button");
  expect((await s.locator("#chat-panel").innerText()).includes("Add a key to use chat"), "no key text");
  expect(errors.length === 0, errors.join("; "));
  await s.screenshot({ path: out }); if (process.env.EXTRA) await s.screenshot({ path: `${process.env.EXTRA}/chat.png` });
  await browser.close(); console.log("part 21 checked");
})().catch((e) => { console.error("FAILED", e.message); process.exit(1); });
