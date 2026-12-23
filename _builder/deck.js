// Usage: node deck.js <decks.json> <final.json> [from] [to]   Lesson decks from..to, plus the final deck when from is 0.
const fs = require("fs"), path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.APPLY_THEME);
const data = JSON.parse(fs.readFileSync(process.argv[2]));
const F = JSON.parse(fs.readFileSync(process.argv[3]));
const [from, to] = [Number(process.argv[4] ?? 0), Number(process.argv[5] ?? 99)];
const THEME = { name: "Skill Teal", headFontFace: "Calibri", bodyFontFace: "Calibri", colors: {
  dk1: "1E293B", lt1: "FFFFFF", dk2: "134E4A", lt2: "F0FDFA", accent1: "0F766E", accent2: "F59E0B",
  accent3: "0F172A", accent4: "B91C1C", accent5: "64748B", accent6: "99F6E4", hlink: "0F766E", folHlink: "64748B" } };
const MONO = "Courier New";
const W = 13.33, X = 0.7, CW = W - 2 * X;

function start(title, footer) {
  const p = new pptxgen(); p.layout = "LAYOUT_WIDE"; p.title = title;
  p.theme = { headFontFace: "Calibri", bodyFontFace: "Calibri" };
  const C = p.SchemeColor;
  const ph = (name, type, x, y, w, h, o) => ({ placeholder: { options: { name, type, x, y, w, h, margin: 0, ...o }, text: "" } });
  p.defineSlideMaster({ title: "COVER", background: { color: C.text2 }, objects: [
    ph("title", "title", X, 2.35, 11.3, 1.7, { fontSize: 46, bold: true, color: C.background1, valign: "middle", align: "left" }),
    ph("body", "body", X, 4.15, 11.3, 0.9, { fontSize: 20, color: C.accent6, valign: "top", align: "left" }) ] });
  p.defineSlideMaster({ title: "CONTENT", background: { color: C.background1 },
    slideNumber: { x: 12.1, y: 6.98, w: 0.55, h: 0.3, fontSize: 11, color: C.accent5, align: "right" }, objects: [
    { text: { text: footer, options: { x: X, y: 6.98, w: 9, h: 0.3, margin: 0, fontSize: 11, color: C.accent5 } } },
    ph("title", "title", X, 0.4, CW, 0.8, { fontSize: 32, bold: true, color: C.text2, valign: "middle", align: "left" }) ] });
  return { p, C };
}
// `code` inside text becomes a coloured mono run.
function rich(t, C, o = {}) {
  return t.split(/(`[^`]+`)/).filter(Boolean).map((s) => s[0] === "`" && s.length > 2
    ? { text: s.slice(1, -1), options: { ...o, fontFace: MONO, bold: true, color: C.accent1 } } : { text: s, options: { ...o } });
}
function rows(items, C, o = {}) { // one paragraph per item
  return items.flatMap((t) => { const r = rich(t, C, o); r[r.length - 1].options.breakLine = true; return r; });
}
function add(d, title, notes, section) {
  const s = d.p.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" }); if (notes) s.addNotes(notes); return s;
}
function circle(s, d, n, x, y, size = 0.5) {
  s.addText(String(n), { shape: d.p.ShapeType.ellipse, x, y, w: size, h: size, margin: 0, align: "center", valign: "middle",
    fontSize: size * 34, bold: true, color: d.C.background1, fill: { color: d.C.accent1 }, objectName: `Number ${n}` });
}
function box(s, d, x, y, w, h, fill = "background2", name = "Card") {
  s.addShape(d.p.ShapeType.roundRect, { x, y, w, h, rectRadius: 0.08, fill: { color: d.C[fill] }, objectName: name });
}
function numbered(s, d, items, x, y, w, step, size = 18) {
  items.forEach((t, i) => { circle(s, d, i + 1, x, y + i * step + (step - 0.42) / 2, 0.42);
    s.addText(rich(t, d.C), { x: x + 0.62, y: y + i * step, w: w - 0.62, h: step, margin: 0, fontSize: size, color: d.C.text1, valign: "middle" }); });
}
function cards(s, d, items, y, h, size = 17) { // [heading, text]
  const g = 0.3, w = (CW - g * (items.length - 1)) / items.length;
  items.forEach(([a, b], i) => { const x = X + i * (w + g); box(s, d, x, y, w, h);
    s.addText(rich(a, d.C), { x: x + 0.25, y: y + 0.2, w: w - 0.5, h: 0.65, margin: 0, fontSize: 20, bold: true, color: d.C.accent1, valign: "middle" });
    s.addText(rich(b, d.C), { x: x + 0.25, y: y + 0.95, w: w - 0.5, h: h - 1.15, margin: 0, fontSize: size, color: d.C.text1, valign: "top" }); });
}
function code(s, d, text, x, y, w, h, maxSize = 18) {
  const L = text.split("\n"), wide = Math.max(...L.map((l) => l.length));
  const size = Math.floor(2 * Math.min(maxSize, ((w - 0.6) * 72) / (wide * 0.605), ((h - 0.4) * 72) / (L.length * 1.2))) / 2;
  if (size < 11) throw new Error("code too small: " + text.slice(0, 50));
  box(s, d, x, y, w, h, "accent3", "Code panel");
  s.addText(L.map((l, i) => ({ text: l || " ", options: { breakLine: i < L.length - 1 } })),
    { x: x + 0.3, y: y + 0.2, w: w - 0.5, h: h - 0.4, margin: 0, fontFace: MONO, fontSize: size, color: d.C.background1, valign: "middle", wrap: false, objectName: "Code" });
}
function image(s, file, x, y, w, alt) { // 1200x700 screenshots
  const h = (w * 700) / 1200;
  s.addImage({ path: file, x, y, w, h, altText: alt, objectName: "Screenshot" });
  return h;
}
async function save(d, out) { await d.p.writeFile({ fileName: out }); await applyTheme(out, THEME); }

async function lesson(L, meta) {
  const d = start(`Lesson ${L.n}: ${L.title}`, `${meta.name}  |  Day ${L.n} of ${meta.parts}`); const { p, C } = d;
  p.addSection({ title: "Learn" });
  let s = p.addSlide({ masterName: "COVER", sectionTitle: "Learn" });
  s.addText(`DAY ${L.n} OF ${meta.parts}`, { x: X, y: 1.6, w: 6, h: 0.5, margin: 0, fontSize: 20, bold: true, color: C.accent2, charSpacing: 2 });
  s.addText(L.title, { placeholder: "title" }); s.addText(meta.name, { placeholder: "body" });
  for (let i = 1; i <= meta.parts; i++) s.addShape(p.ShapeType.ellipse, { x: X + (i - 1) * 0.6, y: 6.2, w: 0.3, h: 0.3, objectName: `Day ${i}`,
    fill: { color: i === L.n ? C.accent2 : i < L.n ? C.accent6 : C.accent1 } });
  s.addNotes(`Welcome the students and say what they will finish today: ${L.goal}\nThe dots show progress through the ${meta.parts} days.`);

  s = add(d, "Today's goal", `Read the goal aloud. Ask who has done something like this before.\nAt the end of class, come back to this slide and check all ${L.outcomes.length} points.`, "Learn");
  box(s, d, X, 1.5, CW, 1.6); s.addText(rich(L.goal, C), { x: X + 0.4, y: 1.5, w: CW - 0.8, h: 1.6, margin: 0, fontSize: 24, color: C.text2, valign: "middle" });
  s.addText("After this lesson you can", { x: X, y: 3.45, w: CW, h: 0.45, margin: 0, fontSize: 20, bold: true, color: C.accent1 });
  numbered(s, d, L.outcomes, X, 4.05, CW, 0.8, 22);

  s = add(d, "The idea in simple words", `Tell the example as a short story first, then connect it to the three terms.\n${L.analogy}`, "Learn");
  s.addText(rich(L.analogy, C), { x: X, y: 1.35, w: CW, h: 1.5, margin: 0, fontSize: 21, italic: true, color: C.text2, valign: "middle" });
  cards(s, d, L.concepts, 3.1, 3.2, 22);

  p.addSection({ title: "Build" });
  for (const c of L.snips) {
    s = add(d, c.title, `File: ${c.file}\nType this code live and explain each point:\n- ${c.notes.join("\n- ").replace(/`/g, "")}`, "Build");
    s.addText(c.file, { x: X, y: 1.15, w: CW, h: 0.35, margin: 0, fontFace: MONO, fontSize: 14, color: C.accent5 });
    const h = Math.min(3.9, Math.max(1.6, c.code.split("\n").length * 0.3 + 0.5));
    code(s, d, c.code, X, 1.6, CW, h, 18);
    numbered(s, d, c.notes, X, 1.6 + h + 0.12, CW, Math.min(0.62, (6.85 - 1.72 - h) / c.notes.length), 17);
  }
  s = add(d, "Build it step by step", "Let students do each step before showing the next one. Walk around and help.", "Build");
  const st = L.build.map((b) => b); const step = Math.min(0.85, 5.3 / st.length);
  numbered(s, d, st, X, 1.4, 6.9, step, st.length > 6 ? 14 : 16);
  s.addText("Run these commands", { x: 8.0, y: 1.4, w: 4.6, h: 0.4, margin: 0, fontSize: 18, bold: true, color: C.accent1 });
  code(s, d, L.run.map((r) => r.replace("pip install -r requirements.txt", "pip install -r\n  requirements.txt")).join("\n"), 8.0, 1.9, 4.63, 0.42 * (L.run.length + 1) + 0.4, 14);

  p.addSection({ title: "Check" });
  s = add(d, "What you should see", `Open: ${L.open || "http://127.0.0.1:8000/"}\nThe screenshot is from the finished code of this part.`, "Check");
  const ih = image(s, L.shot, X, 1.5, 7.6, `Screenshot of the finished work for day ${L.n}`);
  s.addShape(p.ShapeType.rect, { x: X, y: 1.5, w: 7.6, h: ih, fill: { color: C.background1, transparency: 100 }, line: { color: C.accent5, width: 0.75 }, objectName: "Screenshot border" });
  numbered(s, d, L.expected, 8.6, 1.5, 4.03, Math.min(1.45, 4.9 / L.expected.length), 16);
  s.addText(L.open || "http://127.0.0.1:8000/", { x: X, y: 6.1, w: 7.6, h: 0.4, margin: 0, fontFace: MONO, fontSize: 13, color: C.accent5 });

  s = add(d, "Common mistakes and fixes", "Ask students to read the last line of the error first. It usually tells the reason.", "Check");
  const cell = (t, o) => ({ text: rich(t, C), options: { fontSize: 17, color: C.text1, valign: "middle", margin: 0.15, ...o } });
  s.addTable([[{ text: "What you see", options: { bold: true, color: C.background1, fill: { color: C.accent1 }, fontSize: 18, margin: 0.15 } }, { text: "How to fix it", options: { bold: true, color: C.background1, fill: { color: C.accent1 }, fontSize: 18, margin: 0.15 } }],
    ...L.mistakes.map(([a, b]) => [cell(a, { fill: { color: C.background2 } }), cell(b)])],
    { x: X, y: 1.5, w: CW, colW: [5.2, CW - 5.2], rowH: [0.55, 1.1, 1.1, 1.1], border: { type: "solid", pt: 0.75, color: C.accent6 }, objectName: "Mistakes table" });

  s = add(d, "Your task", `Share TASK.txt with the students. It has the same task without the solution.\nExtra challenge for fast students: ${L.extra}`, "Check");
  numbered(s, d, L.task, X, 1.45, 7.3, Math.min(0.95, 4.9 / L.task.length), 19);
  box(s, d, 8.4, 1.45, 4.23, 4.9);
  s.addText("Done when", { x: 8.7, y: 1.6, w: 3.7, h: 0.5, margin: 0, fontSize: 20, bold: true, color: C.accent1 });
  s.addText(rows(L.done, C, { bullet: { indent: 14 }, paraSpaceAfter: 6 }), { x: 8.7, y: 2.15, w: 3.7, h: 2.1, margin: 0, fontSize: 16, color: C.text1, valign: "top" });
  s.addText("Extra challenge", { x: 8.7, y: 4.35, w: 3.7, h: 0.4, margin: 0, fontSize: 18, bold: true, color: C.accent1 });
  s.addText(rich(L.extra, C), { x: 8.7, y: 4.8, w: 3.7, h: 1.45, margin: 0, fontSize: 15, color: C.text1, valign: "top" });

  s = add(d, "Quick quiz", "ANSWERS\n" + L.quiz.map(([q, a], i) => `${i + 1}. ${q}\n   ${a}`).join("\n"), "Check");
  L.quiz.forEach(([q], i) => { const y = 1.5 + i * 1.6; box(s, d, X, y, CW, 1.35); circle(s, d, i + 1, X + 0.35, y + 0.35, 0.65);
    s.addText(rich(q, C), { x: X + 1.35, y, w: CW - 1.7, h: 1.35, margin: 0, fontSize: 23, color: C.text1, valign: "middle" }); });
  s.addText("Answers are in the speaker notes and in README.md", { x: X, y: 6.35, w: CW, h: 0.4, margin: 0, fontSize: 14, color: C.accent5 });
  await save(d, L.out);
}

async function finalDeck(meta, out) {
  const d = start(`${meta.name}: Final Presentation`, meta.name); const { p, C } = d; const X2 = process.env.EXTRA;
  p.addSection({ title: "Project" });
  let s = p.addSlide({ masterName: "COVER", sectionTitle: "Project" });
  s.addText("INTERNSHIP PROJECT", { x: X, y: 1.6, w: 8, h: 0.5, margin: 0, fontSize: 20, bold: true, color: C.accent2, charSpacing: 2 });
  s.addText(meta.name, { placeholder: "title" }); s.addText(meta.tagline, { placeholder: "body" });
  s.addText("Presented by: [Your name]   |   [College]   |   Guide: [Guide name]", { x: X, y: 6.1, w: 11.5, h: 0.5, margin: 0, fontSize: 18, color: C.background1 });
  s.addNotes("Replace the text in square brackets with your own details.");
  if (meta.parts === 21) { // the AI chat slide comes just before the limits
    const at = F.slides.findIndex((x) => /^Limits/.test(x.title));
    F.slides.splice(at < 0 ? F.slides.length - 1 : at, 0, { title: "Users can ask the AI on every page", image: "chat.png",
      points: ["The chat knows the topic of this app and refuses other topics", "Saved data is sent only after the user ticks a box", "Login and 20 messages a day protect the free key"],
      notes: "Explain that the browser talks to Django, and only Django talks to Gemini. The secret key never reaches the browser. If a key is set, ask one question live." });
  }
  for (const x of F.slides) {
    if (x.section) p.addSection({ title: x.section });
    F.cur = x.section || F.cur || "Project";
    s = add(d, x.title, x.notes, F.cur);
    if (x.lead) s.addText(rich(x.lead, C), { x: X, y: 1.3, w: CW, h: 0.85, margin: 0, fontSize: 21, color: C.text2, valign: "middle" });
    if (x.cards) { const n = x.cards.length, per = n > 4 ? 3 : n; const h = n > per ? 2.05 : 3.6;
      for (let i = 0; i < n; i += per) cards(s, d, x.cards.slice(i, i + per), (n > per ? 2.25 : 2.5) + (i / per) * (h + 0.25), h, 21); }
    if (x.flow) { const n = x.flow.length, g = 0.45, w = (CW - g * (n - 1)) / n;
      x.flow.forEach(([a, b], i) => { const cx = X + i * (w + g); box(s, d, cx, 2.6, w, 3.1); circle(s, d, i + 1, cx + w / 2 - 0.3, 2.85, 0.6);
        s.addText(a, { x: cx + 0.1, y: 3.6, w: w - 0.2, h: 0.5, margin: 0, fontSize: 18, bold: true, color: C.accent1, align: "center" });
        s.addText(b, { x: cx + 0.15, y: 4.15, w: w - 0.3, h: 1.4, margin: 0, fontSize: 18, color: C.text1, align: "center", valign: "top" });
        if (i < n - 1) s.addShape(p.ShapeType.rightArrow, { x: cx + w + 0.08, y: 4.0, w: g - 0.16, h: 0.28, fill: { color: C.accent2 }, objectName: "Arrow" }); }); }
    if (x.image) { image(s, `${X2}/${x.image}`, X, 1.5, 8.2, x.title); numbered(s, d, x.points, 9.2, 1.6, 3.43, 1.5, 16); }
    if (x.steps) numbered(s, d, x.steps, X, 1.5, CW, 5.1 / x.steps.length, 20);
    if (x.table) s.addTable(x.table.map((r, i) => r.map((t) => ({ text: t, options: i ? { fontSize: 17, color: C.text1, valign: "middle", margin: 0.12 } : { bold: true, fontSize: 18, color: C.background1, fill: { color: C.accent1 }, valign: "middle", margin: 0.12 } }))),
      { x: X, y: 1.5, w: CW, colW: [3, CW - 3], rowH: Math.min(0.85, 5 / x.table.length), border: { type: "solid", pt: 0.75, color: C.accent6 }, objectName: "Table" });
    if (x.bars) { const hex = THEME.colors;
      s.addChart(p.charts.BAR, [{ name: "Skills", labels: x.bars.map((b) => b[0]), values: x.bars.map((b) => b[1]) }], { x: X, y: 2.3, w: 7.2, h: 4.2, barDir: "bar", chartColors: [C.accent1], barGapWidthPct: 60,
        showValue: true, dataLabelFontSize: 16, dataLabelFontFace: "+mn-lt", dataLabelColor: C.text1, catAxisLabelFontSize: 16, catAxisLabelFontFace: "+mn-lt", catAxisLabelColor: C.text1, catAxisOrientation: "maxMin", valAxisHidden: true, valGridLine: { style: "none" }, altText: x.title });
      s.addText(x.big, { x: 8.5, y: 2.6, w: 4.1, h: 1.5, margin: 0, fontSize: 80, bold: true, color: C.accent1, align: "center" });
      s.addText(x.bigText, { x: 8.5, y: 4.2, w: 4.1, h: 1.2, margin: 0, fontSize: 20, color: C.text1, align: "center", valign: "top" }); }
  }
  s = p.addSlide({ masterName: "COVER", sectionTitle: F.cur });
  s.addText("Thank you", { placeholder: "title" }); s.addText("Questions are welcome", { placeholder: "body" });
  s.addText("GitHub: [your repository link]", { x: X, y: 6.1, w: 11.5, h: 0.5, margin: 0, fontSize: 18, color: C.background1 });
  s.addNotes("Keep the running project open in the browser, so you can answer questions with a live demo.");
  await save(d, out);
}

(async () => {
  for (const L of data.lessons) if (L.n >= from && L.n <= to) await lesson(L, data.meta);
  if (from === 0) await finalDeck(data.meta, path.join(data.out, "final-presentation.pptx"));
})().catch((e) => { console.error(e); process.exit(1); });
