# Part 17: Dashboard and charts

**Project:** Personal Expense Insight Tool | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show the user's spending with three numbers and two charts.

After this part you can:

- Add up and group rows in the database
- Send Python data to JavaScript safely
- Draw charts with Chart.js

## The idea in simple words

A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.

- **Aggregation:** Asking the database for a sum, average or count.
- **Group by:** `values` and `annotate` together give one total for each category.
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
5. Import the sample file to see good charts.

## Files in this part

| File | Status |
|---|---|
| `expenses/services/stats.py` | new |
| `expenses/static/expenses/dashboard.js` | new |
| `expenses/static/expenses/style.css` | changed |
| `expenses/templates/expenses/base.html` | changed |
| `expenses/templates/expenses/dashboard.html` | new |
| `expenses/urls.py` | changed |
| `expenses/views.py` | changed |

## Code explained

### Let the database calculate

`expenses/services/stats.py`

```python
numbers = user.expenses.aggregate(count=Count("id"), total=Sum("amount"))
months = list(user.expenses.annotate(month=TruncMonth("date")).values("month")
              .annotate(total=Sum("amount")).order_by("month"))
groups = list(user.expenses.values("category")
              .annotate(total=Sum("amount")).order_by("-total"))
```

- `aggregate` gives one answer for all rows.
- `TruncMonth` turns every date into its month.
- `Sum` then gives one total for each month.

### Pass data safely

`expenses/templates/expenses/dashboard.html`

```html
{{ stats.month_chart|json_script:"month-data" }}
{{ stats.category_chart|json_script:"category-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`expenses/static/expenses/dashboard.js`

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

- Three cards show the count, the total and the average month
- A line chart shows four months
- Rent has the longest bar

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Import some expenses with this account first. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does Sum do?

   <details><summary>Answer</summary>It adds up all values of one column.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. What does TruncMonth do with 2026-11-16?

   <details><summary>Answer</summary>It changes it to 2026-11-01.</details>

---

Next: [Part 18](../part-18/README.md)
