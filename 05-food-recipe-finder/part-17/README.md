# Part 17: Dashboard and charts

**Project:** AI Food Recipe Finder | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show how well the kitchen matches the recipes, with three numbers and two charts.

After this part you can:

- Calculate an average in the database
- Count missing ingredients
- Draw charts with Chart.js

## The idea in simple words

A shopkeeper looks at his notebook in the evening and sees what customers asked for but he did not have. Tomorrow he buys that first. Our chart does this for your kitchen.

- **Aggregation:** Asking the database for an average, a count or a total.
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
5. Do 3 or more searches to see good charts.

## Files in this part

| File | Status |
|---|---|
| `recipes/services/stats.py` | new |
| `recipes/static/recipes/dashboard.js` | new |
| `recipes/static/recipes/style.css` | changed |
| `recipes/templates/recipes/base.html` | changed |
| `recipes/templates/recipes/dashboard.html` | new |
| `recipes/urls.py` | changed |
| `recipes/views.py` | changed |

## Code explained

### Calculate the numbers

`recipes/services/stats.py`

```python
searches = user.searches.all()
average = searches.aggregate(value=Avg("best_score"))["value"] or 0
recent = list(searches[:10])[::-1]  # the last 10 searches, oldest first
# Look only at the best 3 recipes of each search. Those are worth shopping for.
counter = Counter(
    name for search in searches
    for recipe in search.results[:3] for name in recipe["missing"]
)
top = counter.most_common(6)
```

- `aggregate` does the maths in the database.
- `Counter` finds the food that is missing most often.

### Pass data safely

`recipes/templates/recipes/dashboard.html`

```html
{{ stats.score_chart|json_script:"score-data" }}
{{ stats.missing_chart|json_script:"missing-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`recipes/static/recipes/dashboard.js`

```text
function drawChart(canvasId, dataId, type, options) {
  const element = document.getElementById(dataId);
  if (!element) return;
  const data = JSON.parse(element.textContent);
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

- One function draws every chart.
- `type` is line, bar or doughnut.
- If the data is not on the page, nothing is drawn.

## Expected output

- Three cards show searches, average match and full matches
- A line chart shows your best matches
- A bar chart shows what to buy next

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Use the app a few times first, so there is data to draw. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does Avg do?

   <details><summary>Answer</summary>It calculates the average in the database.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. Which ingredient should you buy first?

   <details><summary>Answer</summary>The one that is missing most often in your best recipes.</details>

---

Next: [Part 18](../part-18/README.md)
