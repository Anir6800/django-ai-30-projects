# Part 17: Dashboard and charts

**Project:** AI Grammar and Tone Rewriter | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show the student's most common mistakes with three numbers and two charts.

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
5. Rewrite all 6 samples to see good charts.

## Files in this part

| File | Status |
|---|---|
| `writer/services/stats.py` | new |
| `writer/static/writer/dashboard.js` | new |
| `writer/static/writer/style.css` | changed |
| `writer/templates/writer/base.html` | changed |
| `writer/templates/writer/dashboard.html` | new |
| `writer/urls.py` | changed |
| `writer/views.py` | changed |

## Code explained

### Calculate the numbers

`writer/services/stats.py`

```python
rewrites = list(user.rewrites.select_related("draft"))
recent = rewrites[:10][::-1]  # the last 10 results, oldest first
counter = Counter(change["name"] for item in rewrites for change in item.changes)
top = counter.most_common(7)
total = counter.total()
```

- `[:10]` takes the last 10 results and `[::-1]` turns the order around.
- `Counter` finds the rules used most often.

### Pass data safely

`writer/templates/writer/dashboard.html`

```html
{{ stats.change_chart|json_script:"change-data" }}
{{ stats.rule_chart|json_script:"rule-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`writer/static/writer/dashboard.js`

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
- `type` is line or bar.

## Expected output

- Three cards show rewrites, all changes and changes per text
- A line chart shows the changes in your last 10 texts
- A bar chart shows the rules used most often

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

3. What is a good sign in the line chart?

   <details><summary>Answer</summary>Fewer changes over time. It means fewer mistakes.</details>

---

Next: [Part 18](../part-18/README.md)
