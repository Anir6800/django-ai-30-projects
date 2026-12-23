# Part 17: Dashboard and charts

**Project:** Plant Disease Identifier | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show all checks of a user with three numbers and two charts.

After this part you can:

- Count rows in groups
- Send Python data to JavaScript safely
- Draw charts with Chart.js

## The idea in simple words

A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.

- **annotate:** Adds a calculated value to each group, such as the number of checks per result.
- **Slice:** `checkups[:10]` reads only the ten newest rows.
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
5. Check all four sample leaves to see good charts.

## Files in this part

| File | Status |
|---|---|
| `plantcare/services/stats.py` | new |
| `plantcare/static/plantcare/dashboard.js` | new |
| `plantcare/static/plantcare/style.css` | changed |
| `plantcare/templates/plantcare/base.html` | changed |
| `plantcare/templates/plantcare/dashboard.html` | new |
| `plantcare/urls.py` | changed |
| `plantcare/views.py` | changed |

## Code explained

### Count results in groups

`plantcare/services/stats.py`

```python
checkups = Checkup.objects.filter(leaf__owner=user).select_related("leaf__crop")
rows = checkups.values("sign").annotate(total=Count("id")).order_by("-total")
names = dict(Checkup.RESULTS)
recent = [checkup for checkup in checkups[:10] if checkup.shares][::-1]  # oldest first
```

- `values("sign")` makes one group for each result.
- `[::-1]` turns the list around, so the chart goes from old to new.

### Pass data safely

`plantcare/templates/plantcare/dashboard.html`

```html
{{ stats.sign_chart|json_script:"sign-data" }}
{{ stats.green_chart|json_script:"green-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`plantcare/static/plantcare/dashboard.js`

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

- Three cards show photos, checks and checks with a sign
- A bar chart shows how often each result appeared
- A line chart shows how green the recent leaves were

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Check some leaves first. |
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
