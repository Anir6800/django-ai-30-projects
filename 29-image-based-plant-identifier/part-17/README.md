# Part 17: Dashboard and charts

**Project:** Image-Based Plant Identifier | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show all searches of a user with three numbers and two charts.

After this part you can:

- Count rows in groups
- Send Python data to JavaScript safely
- Draw charts with Chart.js

## The idea in simple words

A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.

- **Count:** Counts the rows in each group, such as how often you confirmed Hibiscus.
- **Max:** Finds the biggest number, here the points of the closest plant.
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
5. Search with all four sample leaves and choose the plants.

## Files in this part

| File | Status |
|---|---|
| `plantid/services/stats.py` | new |
| `plantid/static/plantid/dashboard.js` | new |
| `plantid/static/plantid/style.css` | changed |
| `plantid/templates/plantid/base.html` | changed |
| `plantid/templates/plantid/dashboard.html` | new |
| `plantid/urls.py` | changed |
| `plantid/views.py` | changed |

## Code explained

### Count plants in groups

`plantid/services/stats.py`

```python
found = results.exclude(chosen_plant=None)
rows = found.values("chosen_plant__name").annotate(total=Count("id")).order_by("-total")
```

- `exclude` removes results without a choice.
- `values(...)` makes one group for each plant name.
- `-total` puts the biggest group first.

### Pass data safely

`plantid/templates/plantid/dashboard.html`

```html
{{ stats.plant_chart|json_script:"plant-data" }}
{{ stats.score_chart|json_script:"score-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`plantid/static/plantid/dashboard.js`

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
- `type` is bar or line.

## Expected output

- Three cards show photos, searches and confirmed plants
- A bar chart shows the plants you confirmed
- A line chart shows the points of the closest plant

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The first chart is empty | Click This is my plant on some results first. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does annotate with Count do?

   <details><summary>Answer</summary>It counts the rows in each group.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. Which chart is better for change over time?

   <details><summary>Answer</summary>A line chart.</details>

---

Next: [Part 18](../part-18/README.md)
