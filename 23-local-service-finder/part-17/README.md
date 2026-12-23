# Part 17: Dashboard and charts

**Project:** Local Service Finder | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show your bookings and the usual price of every service with numbers and charts.

After this part you can:

- Group rows and calculate an average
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
5. Make 3 or more bookings to see good charts.

## Files in this part

| File | Status |
|---|---|
| `services_app/services/stats.py` | new |
| `services_app/static/services_app/dashboard.js` | new |
| `services_app/static/services_app/style.css` | changed |
| `services_app/templates/services_app/base.html` | changed |
| `services_app/templates/services_app/dashboard.html` | new |
| `services_app/urls.py` | changed |
| `services_app/views.py` | changed |

## Code explained

### Calculate the numbers

`services_app/services/stats.py`

```python
counts = Counter(user.bookings.values_list("status", flat=True))
prices = dict(
    Provider.objects.order_by().values_list("category").annotate(average=Avg("rate"))
)
```

- `Counter` counts the bookings of each status.
- `values_list` and `annotate` give one average price for each category.

### Pass data safely

`services_app/templates/services_app/dashboard.html`

```html
{{ stats.status_chart|json_script:"status-data" }}
{{ stats.price_chart|json_script:"price-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`services_app/static/services_app/dashboard.js`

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

- Three cards show bookings, completed work and waiting requests
- One chart shows your bookings by status
- One chart compares the average price of each service

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Make a booking first. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does Avg do?

   <details><summary>Answer</summary>It calculates the average in the database.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. Rates are 200, 250, 300 and 350. What is the average?

   <details><summary>Answer</summary>275.</details>

---

Next: [Part 18](../part-18/README.md)
