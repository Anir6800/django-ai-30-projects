# Part 17: Dashboard and charts

**Project:** AI Travel Day Planner | **Day 17 of 21** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show the user's travel plans with three numbers and two charts.

After this part you can:

- Calculate totals and averages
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
5. Make 3 or more plans to see good charts.

## Files in this part

| File | Status |
|---|---|
| `travel/services/stats.py` | new |
| `travel/static/travel/dashboard.js` | new |
| `travel/static/travel/style.css` | changed |
| `travel/templates/travel/base.html` | changed |
| `travel/templates/travel/dashboard.html` | new |
| `travel/urls.py` | changed |
| `travel/views.py` | changed |

## Code explained

### Calculate the numbers

`travel/services/stats.py`

```python
plans = Plan.objects.filter(trip__owner=user).select_related("trip")
totals = plans.aggregate(average=Avg("total_cost"), km=Sum("total_km"))
recent = list(plans[:10])[::-1]  # the last 10 plans, oldest first
kinds = Counter(stop["interest"] for plan in plans for stop in plan.stops).most_common()
```

- `aggregate` does the maths in the database.
- `Counter` counts the stops of each interest.

### Pass data safely

`travel/templates/travel/dashboard.html`

```html
{{ stats.cost_chart|json_script:"cost-data" }}
{{ stats.interest_chart|json_script:"interest-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`travel/static/travel/dashboard.js`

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
- `options` changes the direction and the titles.

## Expected output

- Three cards show plans, average cost and distance
- One chart shows the cost of each plan
- One chart shows which interests you visit most

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Make some plans first. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does Avg do?

   <details><summary>Answer</summary>It calculates the average in the database.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. Why is the second chart horizontal?

   <details><summary>Answer</summary>Long names are easier to read beside the bars.</details>

---

Next: [Part 18](../part-18/README.md)
