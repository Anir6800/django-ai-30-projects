# Part 17: Dashboard and charts

**Project:** Smart Parking Slot Finder | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show your bookings and the busiest hours and places with numbers and charts.

After this part you can:

- Group rows and calculate an average
- Send Python data to JavaScript safely
- Draw charts with Chart.js

## The idea in simple words

A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.

- **Aggregation:** Asking the database for an average, maximum or total.
- **Group by:** One result for each group, for example one average for each hour.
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
5. Book 2 or more slots to see your own numbers.

## Files in this part

| File | Status |
|---|---|
| `parking/services/stats.py` | new |
| `parking/static/parking/dashboard.js` | new |
| `parking/static/parking/style.css` | changed |
| `parking/templates/parking/base.html` | changed |
| `parking/templates/parking/dashboard.html` | new |
| `parking/urls.py` | changed |
| `parking/views.py` | changed |

## Code explained

### One average for each group

`parking/services/stats.py`

```python
def average_by(field):
    """The average percent for each hour or each area."""
    groups = HourRecord.objects.order_by(field).values_list(field)
    rows = groups.annotate(average=Avg("percent"))
    return [(name, round(average)) for name, average in rows]
```

- `values_list` and `annotate` together make the groups.
- The same function works for hours and for areas.

### Pass data safely

`parking/templates/parking/dashboard.html`

```html
{{ stats.hour_chart|json_script:"hour-data" }}
{{ stats.area_chart|json_script:"area-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`parking/static/parking/dashboard.js`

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
- `type` decides between a line and bars.

## Expected output

- Three cards show bookings, hours and total price
- The line chart shows which hours are busy
- The bar chart shows the fullest area first

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Run `python manage.py seed_demo` to add past data. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does Avg do?

   <details><summary>Answer</summary>It calculates the average in the database.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. Three hours are 40, 60 and 80 percent full. What is the average?

   <details><summary>Answer</summary>60 percent.</details>

---

Next: [Part 18](../part-18/README.md)
