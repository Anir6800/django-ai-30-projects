# Part 17: Dashboard and charts

**Project:** AI Resume Skill-Gap Analyzer | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show the student's progress with three numbers and two charts.

After this part you can:

- Calculate average and best score
- Send Python data to JavaScript safely
- Draw charts with Chart.js

## The idea in simple words

A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.

- **Aggregation:** Asking the database for an average, maximum or total.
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
5. Run 3 or more analyses to see good charts.

## Files in this part

| File | Status |
|---|---|
| `analyzer/services/stats.py` | new |
| `analyzer/static/analyzer/dashboard.js` | new |
| `analyzer/static/analyzer/style.css` | changed |
| `analyzer/templates/analyzer/base.html` | changed |
| `analyzer/templates/analyzer/dashboard.html` | new |
| `analyzer/urls.py` | changed |
| `analyzer/views.py` | changed |

## Code explained

### Calculate the numbers

`analyzer/services/stats.py`

```python
analyses = user.analyses.select_related("job")
totals = analyses.aggregate(average=Avg("score"), best=Max("score"))
recent = list(analyses[:10])[::-1]  # the last 10 results, oldest first
counter = Counter(skill for analysis in analyses for skill in analysis.missing)
top = counter.most_common(6)
```

- `aggregate` does the maths in the database.
- `Counter` finds the skills missing most often.

### Pass data safely

`analyzer/templates/analyzer/dashboard.html`

```html
{{ stats.score_chart|json_script:"score-data" }}
{{ stats.skill_chart|json_script:"skill-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`analyzer/static/analyzer/dashboard.js`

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

- Three cards show total, average and best score
- A line chart shows your scores
- A bar chart shows the skills you miss most

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Do some analyses first. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does Avg do?

   <details><summary>Answer</summary>It calculates the average in the database.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. Which chart is better for progress over time?

   <details><summary>Answer</summary>A line chart.</details>

---

Next: [Part 18](../part-18/README.md)
