# Part 17: Dashboard and charts

**Project:** Smart Lost-and-Found Matcher | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show what is happening on campus with four numbers and two charts.

After this part you can:

- Count rows in groups
- Send Python data to JavaScript safely
- Draw charts with Chart.js

## The idea in simple words

A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.

- **annotate:** Adds a calculated value to each group, such as the number of items per place.
- **Count:** Counts rows inside the database, which is faster than counting in Python.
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
5. Add a Dashboard link to the menu.

## Files in this part

| File | Status |
|---|---|
| `lostfound/services/stats.py` | new |
| `lostfound/static/lostfound/dashboard.js` | new |
| `lostfound/static/lostfound/style.css` | changed |
| `lostfound/templates/lostfound/base.html` | changed |
| `lostfound/templates/lostfound/dashboard.html` | new |
| `lostfound/urls.py` | changed |
| `lostfound/views.py` | changed |

## Code explained

### Count items in groups

`lostfound/services/stats.py`

```python
places = waiting.values("place__name").annotate(total=Count("id")).order_by("-total")[:6]
by_category = dict(
    waiting.values_list("category").annotate(total=Count("id")).order_by("-total")
)
```

- `values` makes one group for each place.
- `order_by("-total")` puts the biggest group first.

### Pass data safely

`lostfound/templates/lostfound/dashboard.html`

```html
{{ stats.place_chart|json_script:"place-data" }}
{{ stats.category_chart|json_script:"category-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`lostfound/static/lostfound/dashboard.js`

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
- The box around the canvas has a fixed height.

## Expected output

- Four cards show lost, found, returned and waiting claims
- One chart shows the places with the most reports
- The other chart shows the categories

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Run `seed_demo` or report some items first. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does annotate with Count do?

   <details><summary>Answer</summary>It counts the rows in each group.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. How can this dashboard help a college?

   <details><summary>Answer</summary>It shows where things are lost most often, so staff can check those places.</details>

---

Next: [Part 18](../part-18/README.md)
