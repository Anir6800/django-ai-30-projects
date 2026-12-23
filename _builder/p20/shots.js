// Usage: node shots.js <part> <port> <output.png>. Uses the app like a student and takes a screenshot.
require("./kit.js")(async ({ part, page, go, see, save, adminLogin, extraShot, mobile, common, expect }) => {
  const addRow = async () => {
    await go("/templates/add/");
    await page.fill("#id_name", "My meeting reply"); await page.selectOption("#id_intent", "meeting");
    await page.fill("#id_body", 'Thank you for writing about "{topic}".\n\n{points}\n\nSee you soon.');
    await save(); await page.waitForSelector("text=Back to email templates"); await see("My meeting reply");
  };
  const EMAILS = [
    ["Mr. Nair", "Broken tap in room 12", "The tap in room 12 is broken since Monday. I am unhappy because nobody came to repair it.", "The plumber will come on Tuesday morning\nYou can use the tap near room 10 until then", "sorry", "normal"],
    ["Rohan", "Python exam", "Which chapters are important for the Python exam? How should I prepare?", "Chapters 1 to 6 are important", "friendly", "short"],
    ["Meera", "Your notes", "Thank you so much for the notes. They helped me a lot.", "I will share the next chapter on Friday", "friendly", "normal"],
    ["Ms. Joshi", "Project review meeting", "Can we meet on Thursday at 11 am to review your project? Please confirm the time.", "I can come on Thursday at 11 am\nI will bring my laptop and the report", "formal", "normal"],
  ];
  const fillEmail = async ([n, s, b, k, t, l]) => {
    await go("/inbox/add/"); await page.fill("#id_sender_name", n); await page.fill("#id_subject", s); await page.fill("#id_body", b);
    await page.fill("#id_key_points", k); await page.selectOption("#id_tone", t); await page.selectOption("#id_length", l);
  };
  const paste = async (e) => { await fillEmail(e); await save(); await page.waitForSelector("text=Back to inbox"); };
  const answer = async (subject) => {
    await go("/reply/"); await page.selectOption("#id_email", { label: subject }); await save(); await page.waitForSelector("#reply-text");
    return page.locator("#reply-text").innerText();
  };
  await common({ headline: "Write a polite reply in one minute", list: "/templates/", add: "/templates/add/", addRow });
  if (part === 6) await adminLogin("/admin/mailhelper/emailtemplate/", "6 email templates");
  if (part === 7) { expect(await go("/templates/999/") === 404, "404"); await go("/templates/"); expect(await page.locator("main .card").count() === 6, "6 cards"); }
  if (part === 8) { await addRow(); await go("/templates/add/"); }
  if (part === 9) {
    await go("/templates/1/edit/"); await page.fill("#id_body", "Hello"); await save(); await see("Write {points} where your own answer");
    await go("/templates/2/delete/"); await save(); await see("Email template deleted.");
    await go("/templates/1/edit/"); await save(); await see("Email template updated.");
  }
  if (part >= 12 && part !== 19) for (const e of EMAILS) await paste(e);
  if (part === 12) { await go("/inbox/"); await see("Broken tap"); await fillEmail(EMAILS[3]); await page.setViewportSize({ width: 1200, height: 960 }); }
  if (part === 13 || part === 14) {
    expect((await answer("Broken tap in room 12")).includes("I am sorry for the trouble."), "sorry"); await see("<strong>Complaint</strong>");
    expect(!(await answer("Python exam")).includes("not clear"), "short"); await see("<strong>Question</strong>");
    const text = await answer("Project review meeting"); console.log(text); expect(text.includes("- I can come on Thursday at 11 am."), "points");
    await see("<strong>Meeting</strong>"); if (part === 14) await see("Demo mode");
  }
  if (part >= 15 && part !== 19) { for (const e of EMAILS) console.log(await answer(e[1]) + "\n===="); await see("Demo mode"); }
  if (part === 15) {
    await page.click("text=Change it"); await page.fill("#id_subject", "Re: Project review on Thursday"); await save(); await page.waitForSelector("text=Reply updated.");
    await see("Re: Project review on Thursday"); await go("/history/"); await see("Mr. Nair"); await page.locator("td a").first().click(); await page.waitForSelector("#copy-button");
  }
  if (part === 16) {
    await go("/history/?intent=meeting"); expect(await page.locator("td a").count() === 1, "one meeting"); await go("/templates/?page=2"); await see("page=1");
    await go("/templates/?q=meeting"); await see("Reply to a meeting invitation"); await go("/history/");
  }
  if (part === 17 || part === 20) { await go("/dashboard/"); await see("Emails without a reply"); await page.waitForTimeout(1200); }
  if (part === 18) { await go("/api/replies/"); await see("template_name"); await go("/api/templates/"); await see("HTTP 200 OK"); }
  if (part === 20 && process.env.EXTRA) {
    await extraShot("dashboard"); await go("/history/"); await page.locator("td a").first().click(); await page.waitForSelector("#copy-button"); await extraShot("result");
    await mobile(["/", "/templates/", "/inbox/", "/inbox/add/", "/reply/", "/dashboard/", "/history/", "/history/1/"]);
    await go("/history/"); await page.locator("td a").first().click(); await page.waitForSelector("#copy-button");
  }
});
