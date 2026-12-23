// A pretend microphone, so the check can test the Speak button without sending audio anywhere.
const fakeMic = () => {
  window.SpeechRecognition = class {
    start() { setTimeout(() => { this.onresult({ results: [[{ transcript: "good morning how you" }]] }); this.onend(); }, 50); }
    stop() { this.onend(); }
  };
};
require("./kit.js")({
  app: "speaking", e: "phrase", es: "phrases", headline: "one phrase at a time",
  admin: ["/admin/speaking/phrase/", "24 phrases"], detailText: "Good morning, how are you?", listText: "Mañana voy a trabajar",
  added: "See you tomorrow", badError: "at least 2 words",
  fill: async ({ page }) => {
    await page.selectOption("#id_language", { label: "English" });
    await page.fill("#id_text", "See you tomorrow"); await page.fill("#id_meaning", "You will meet again the next day");
  },
  bad: async ({ page }) => { await page.fill("#id_text", "Hello"); },
  init: fakeMic, mobile: ["/history/", "/phrases/5/practice/"],
  result: async ({ page, go, see }) => { await go("/history/"); await page.locator("tr", { hasText: "February" }).locator("a").last().click(); await see("Practice tip"); },
  steps: async (h) => {
    const { page, part, go, see, save, expect } = h;
    const practise = async (id, said) => { await go(`/phrases/${id}/practice/`); await page.fill("#id_said", said); await page.click("text=3. Check"); };
    await go("/phrases/1/practice/"); await see("may send your voice"); await page.click("#listen"); await page.click("#mic"); await page.waitForTimeout(150);
    expect(await page.inputValue("#id_said") === "good morning how you", "voice text missing");
    await page.click("text=3. Check"); await see(part >= 13 ? "80%" : "We received");
    if (part >= 13) await practise(5, "The weather is usual beautiful in the February");
    if (part >= 13) { await see("heard:"); await see("extra"); }
    if (part >= 14) await see("Demo mode");
    if (part >= 15) {
      await practise(7, "नमस्ते आप कैसे हैं"); await see("100%");
      await practise(15, "je voudrais un café s'il vous plaît"); await see("100%");
      await practise(12, "मैं कंप्यूटर पढ़ता हूँ"); await practise(5, "The weather is usually beautiful in February"); await practise(6, "She sells sea shells by the sea shore");
      await go("/history/");
    }
    if (part === 16) { await go("/history/?result=practise"); await see("Below 80%"); await go("/phrases/?q=water"); await see("पानी"); await go("/phrases/?q=how&page=1"); }
    if (part === 17) { await go("/dashboard/"); await see("Average score"); await page.waitForTimeout(1200); }
    if (part === 18) { await go("/api/attempts/"); await see("tip_source"); await go("/api/phrases/"); await see("HTTP 200 OK"); }
  },
});
