const fs = require("fs"), path = require("path");
const answers = () => Object.fromEntries(fs.readFileSync(path.join(process.env.PART_DIR, "samples/sample_answers.txt"), "utf8")
  .trim().split("\n").map((l) => l.split(" :: ")));
// A pretend microphone, so the check can test the Speak button without sending audio anywhere.
const fakeMic = () => {
  window.SpeechRecognition = class {
    start() { setTimeout(() => { const r = [{ transcript: "I also used this in my college project" }]; r.isFinal = true; this.onresult({ resultIndex: 0, results: [r] }); }, 50); }
    stop() { this.onend(); }
  };
};
require("./kit.js")({
  app: "interview", e: "question", es: "questions", headline: "Practise your interview",
  admin: ["/admin/interview/question/", "32 questions"], detailText: "mutable", listText: "Where do you see yourself",
  added: "What is a loop in Python?", badError: "at least 2 key points",
  fill: async ({ page }) => {
    await page.selectOption("#id_role", { label: "Python Developer" });
    await page.fill("#id_text", "What is a loop in Python?");
    await page.fill("#id_key_points", "repeat/again, for, while, condition");
  },
  bad: async ({ page }) => { await page.fill("#id_key_points", "only one point"); },
  init: fakeMic, mobile: ["/interviews/", "/interviews/start/"],
  result: async ({ page, go, see }) => { await go("/interviews/"); await page.locator("td a").first().click(); await see("Coach feedback"); },
  steps: async (h) => {
    const { page, part, go, see, save, expect } = h, known = answers();
    const interview = async (role, voice) => {
      await go("/interviews/start/"); await page.selectOption("#id_role", { label: role }); await save();
      for (let n = 1; n <= 5; n++) {
        await see(`Question ${n} of 5`); await see("may send your voice");
        const q = (await page.locator("main h1").innerText()).trim();
        expect(role !== "Python Developer" || known[q], `no sample answer for ${q}`);
        await page.fill("#id_text", known[q] || "I made a project with my team, gave an example, checked the data in a table and learned a new skill.");
        if (voice && n === 1) {
          await page.click("#mic"); await page.waitForTimeout(150);
          expect((await page.inputValue("#id_text")).endsWith("college project"), "voice text missing"); await page.click("#mic");
        }
        await save();
      }
    };
    await interview("Python Developer", true);
    if (part >= 13) await see("Interview score"); else await see("Answered by voice");
    if (part >= 14) await see("Demo mode");
    if (part >= 15) { await interview("Data Analyst"); await interview("HR Round"); await interview("Python Developer"); await go("/interviews/"); await see("HR Round"); }
    if (part === 16) { await go("/questions/?q=sql&level=medium"); await see("GROUP BY"); await go("/questions/?q=python&page=1"); }
    if (part === 17) { await go("/dashboard/"); await see("Average score"); await page.waitForTimeout(1200); }
    if (part === 18) { await go("/api/interviews/"); await see("feedback_source"); await go("/api/questions/"); await see("HTTP 200 OK"); }
  },
});
