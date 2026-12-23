const fs = require("fs"), path = require("path"), { execFileSync } = require("child_process");
const TALK = "Volcanoes are openings in the crust of the earth. Hot melted rock under the ground is called magma. When magma comes out of a volcano, it is called lava. Lava is very hot and it cools slowly. When lava cools, it becomes solid rock. Some volcanoes are active, and other volcanoes are sleeping for many years. Scientists watch active volcanoes and warn people before danger.";
require("./kit.js")({
  app: "lectures", e: "lecture", es: "lectures", headline: "Turn a long lecture",
  admin: ["/admin/lectures/lecture/", "5 lectures"], detailText: "chlorophyll", listText: "Supply and demand",
  added: "Volcanoes for beginners", badError: "at least 50 words",
  fill: async ({ page }) => {
    await page.fill("#id_title", "Volcanoes for beginners");
    await page.selectOption("#id_subject", { index: 1 });
    await page.fill("#id_transcript", TALK);
  },
  bad: async ({ page }) => { await page.fill("#id_transcript", "Too short"); },
  mobile: ["/notes/", "/lectures/upload/"],
  result: async ({ page, go, see }) => { await go("/notes/"); await page.locator("td a").first().click(); await see("Quiz result"); },
  steps: async (h) => {
    const { page, part, go, see, save, expect, dir } = h, file = (n) => path.join(dir, "samples", n);
    const upload = async (audio, text) => {
      await go("/lectures/upload/"); await page.fill("#id_title", "The water cycle"); await page.selectOption("#id_subject", { index: 1 });
      await page.setInputFiles("#id_audio", audio); await page.fill("#id_transcript", text); await save();
    };
    const notes = async (id, wrong) => { // the page shows the notes; then answer the quiz
      await go(`/lectures/${id}/`); await page.click("text=Make notes"); await see("Summary");
      if (part < 15) return;
      const n = await page.locator("fieldset").count(); expect(n === 5, `quiz has ${n} questions`);
      const pk = page.url().match(/notes\/(\d+)/)[1];
      const ask = `import json; from lectures.models import NoteSet; print(json.dumps([q["answer"] for q in NoteSet.objects.get(pk=${pk}).questions]))`;
      const key = JSON.parse(execFileSync(process.env.PY || "python", ["manage.py", "shell", "-v", "0", "-c", ask], { cwd: dir }));
      for (let i = 0; i < n; i++) {
        const f = page.locator("fieldset").nth(i);
        await f.locator(i < wrong ? `input:not([value="${key[i]}"])` : `input[value="${key[i]}"]`).first().check();
      }
      await page.locator("form[action^='/notes/'] button").click(); await see(`Quiz result: ${100 - 20 * wrong}%`);
    };
    const fake = path.join(dir, "fake.mp3"); fs.writeFileSync(fake, "only text");
    await upload(fake, ""); await see("Please upload a real MP3 or WAV file.");
    if (part === 14) { await upload(file("sample_tone.wav"), ""); await page.click("text=Make transcript"); await see("not the words of your audio"); }
    await upload(file("sample_tone.wav"), fs.readFileSync(file("sample_lecture.txt"), "utf8")); await see("groundwater"); await see("<audio");
    if (part >= 13) await notes(new URL(page.url()).pathname.match(/\d+/)[0], 1);
    if (part >= 14) await see("Demo mode");
    if (part >= 15) { await notes(1, 3); await notes(3, 2); await notes(4, 1); await notes(2, 0); }
    if (part === 15) await see("Correct");
    if (part === 16) { await go("/notes/?q=water"); await see("The water cycle"); await go("/lectures/?q=water&page=1"); await see("Photosynthesis"); }
    if (part === 17) { await go("/dashboard/"); await see("Average quiz score"); await page.waitForTimeout(1200); }
    if (part === 18) { await go("/api/notes/"); await see("sections"); await go("/api/lectures/"); await see("HTTP 200 OK"); }
  },
});
