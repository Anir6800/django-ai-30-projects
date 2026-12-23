# Part 17: Dashboard and charts

**Project:** Smart Document Summarizer | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show the user's reading history with three numbers and two charts.

After this part you can:

- Calculate totals with Python
- Send Python data to JavaScript safely
- Draw charts with Chart.js

## The idea in simple words

A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.

- **Total:** We add the words of all summaries and compare before with after.
- **Counter:** A Python tool that counts how often each item appears.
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
5. Make 3 or more summaries to see good charts.

## Files in this part

| File | Status |
|---|---|
| `docs/services/stats.py` | new |
| `docs/static/docs/dashboard.js` | new |
| `docs/static/docs/style.css` | changed |
| `docs/templates/docs/base.html` | changed |
| `docs/templates/docs/dashboard.html` | new |
| `docs/urls.py` | changed |
| `docs/views.py` | changed |

## Code explained

### Calculate the numbers

`docs/services/stats.py`

```python
summaries = list(user.summaries.select_related("document__category"))
before = sum(item.words_before for item in summaries)
after = sum(item.words_after for item in summaries)
recent = summaries[:10][::-1]  # the last 10 summaries, oldest first
top = Counter(item.document.category.name for item in summaries).most_common(6)
```

- Only the user's own summaries are used.
- `[:10][::-1]` takes the newest 10 and turns them around.
- `Counter` counts the summaries for each category.

### Pass data safely

`docs/templates/docs/dashboard.html`

```html
{{ stats.line_chart|json_script:"line-data" }}
{{ stats.bar_chart|json_script:"bar-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`docs/static/docs/dashboard.js`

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

- Three cards show summaries, words and how much shorter
- A line chart shows your last 10 summaries
- A bar chart shows your summaries for each category

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Save some results first. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does [::-1] do to a list?

   <details><summary>Answer</summary>It turns the list around.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. Which chart is better for changes over time?

   <details><summary>Answer</summary>A line chart.</details>

---

Next: [Part 18](../part-18/README.md)
