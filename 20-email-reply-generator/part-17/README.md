# Part 17: Dashboard and charts

**Project:** AI Email Reply Generator | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show which emails the user gets most often, with three numbers and two charts.

After this part you can:

- Count items with Counter
- Send Python data to JavaScript safely
- Draw charts with Chart.js

## The idea in simple words

A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.

- **Counter:** A Python tool that counts how often each item appears.
- **json_script:** A safe way to give Python data to JavaScript.
- **Chart.js:** A free JavaScript library that draws charts.

## Run this part

This folder is a complete project. Open a terminal **inside this folder** and run:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Or on Mac/Linux:

```bash
source venv/bin/activate
```

Then:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/dashboard/ in your browser.

## Build it yourself, step by step

1. Write `services/stats.py`.
2. Add the dashboard view and URL.
3. Create `dashboard.html` with cards and two canvas tags.
4. Write `dashboard.js`.
5. Answer all sample emails to see good charts.

## Files in this part

| File | Status |
|---|---|
| `mailhelper/services/stats.py` | new |
| `mailhelper/static/mailhelper/dashboard.js` | new |
| `mailhelper/static/mailhelper/style.css` | changed |
| `mailhelper/templates/mailhelper/base.html` | changed |
| `mailhelper/templates/mailhelper/dashboard.html` | new |
| `mailhelper/urls.py` | changed |
| `mailhelper/views.py` | changed |

## Code explained

### Calculate the numbers

`mailhelper/services/stats.py`

```python
answered = {reply.email_id for reply in replies}
words = [len(reply.text.split()) for reply in replies]
intents = Counter(reply.intent for reply in replies)
tones = Counter(reply.email.tone for reply in replies)
```

- `{ }` makes a set, so each email is counted once.
- `Counter` counts the kinds and the tones.

### Pass data safely

`mailhelper/templates/mailhelper/dashboard.html`

```html
{{ stats.intent_chart|json_script:"intent-data" }}
{{ stats.tone_chart|json_script:"tone-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`mailhelper/static/mailhelper/dashboard.js`

```text
function drawChart(canvasId, dataId, type, options) {
  const data = readData(dataId);
  if (!data) return;
  new Chart(document.getElementById(canvasId), {
    type: type,
    data: {
      labels: data.labels,
      datasets: [{ data: data.values, borderColor: BRAND, backgroundColor: BRAND }],
    },
    options: {
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      ...options,
    },
  });
}
```

- One function draws both charts.
- `options` decides if the bars stand or lie.

## Expected output

- Three cards show replies, emails without a reply and average words
- One chart shows the kinds of email
- One chart shows the tones you used

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Save some results first. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does Counter do?

   <details><summary>Answer</summary>It counts how often each item appears.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. What does Counter give for an item that never appeared?

   <details><summary>Answer</summary>It gives 0, not an error.</details>

---

Next: [Part 18](../part-18/README.md)
