# Part 17: Dashboard and charts

**Project:** Fake Product Review Detector | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show all your checks in one place with three numbers and two charts.

After this part you can:

- Calculate averages and counts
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
5. Check 5 or more reviews to see good charts.

## Files in this part

| File | Status |
|---|---|
| `reviews/services/stats.py` | new |
| `reviews/static/reviews/dashboard.js` | new |
| `reviews/static/reviews/style.css` | changed |
| `reviews/templates/reviews/base.html` | changed |
| `reviews/templates/reviews/dashboard.html` | new |
| `reviews/urls.py` | changed |
| `reviews/views.py` | changed |

## Code explained

### Calculate the numbers

`reviews/services/stats.py`

```python
checks = user.checks.select_related("review")
average = checks.aggregate(average=Avg("score"))["average"]
recent = list(checks[:10])[::-1]  # the last 10 results, oldest first
counter = Counter(sign["name"] for check in checks for sign in check.signs)
top = counter.most_common(7)
```

- `aggregate` does the maths in the database.
- `Counter` finds the signs that appear most often.

### Pass data safely

`reviews/templates/reviews/dashboard.html`

```html
{{ stats.score_chart|json_script:"score-data" }}
{{ stats.sign_chart|json_script:"sign-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`reviews/static/reviews/dashboard.js`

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

- Three cards show checks, average score and high scores
- A line chart shows your last 10 scores
- A bar chart shows the signs found most often

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Save some results first. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does Avg do?

   <details><summary>Answer</summary>It calculates the average in the database.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. Which chart is better to compare signs?

   <details><summary>Answer</summary>A bar chart.</details>

---

Next: [Part 18](../part-18/README.md)
