# Part 17: Dashboard and charts

**Project:** AI Fitness Workout Generator | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show the last four weeks in three numbers and two charts, without targets or pressure.

After this part you can:

- Put dates into week groups
- Send Python data to JavaScript safely
- Design numbers that do not judge

## The idea in simple words

A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.

- **Integer division:** `//` drops the rest. Day 0 to 6 becomes week 0, day 7 to 13 becomes week 1.
- **Counter:** A Python tool that adds up values for each name.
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
5. Mark some workouts as done to test the charts.

## Files in this part

| File | Status |
|---|---|
| `fitness/services/stats.py` | new |
| `fitness/static/fitness/dashboard.js` | new |
| `fitness/static/fitness/style.css` | changed |
| `fitness/templates/fitness/base.html` | changed |
| `fitness/templates/fitness/dashboard.html` | new |
| `fitness/urls.py` | changed |
| `fitness/views.py` | changed |

## Code explained

### Add up the minutes

`fitness/services/stats.py`

```python
for log in logs:
    weeks[(log.date - first).days // 7] += log.minutes
    for step in log.plan.week[log.day]["steps"]:
        areas[step.get("muscle")] += step["minutes"]  # warm-up has no area
```

- `days // 7` gives the week number from 0 to 3.
- Each step adds its minutes to one area.

### Pass data safely

`fitness/templates/fitness/dashboard.html`

```html
{{ stats.week_chart|json_script:"week-data" }}
{{ stats.area_chart|json_script:"area-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`fitness/static/fitness/dashboard.js`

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
      datasets: { bar: { maxBarThickness: 42 } },
      plugins: { legend: { display: false } },
      ...options,
    },
  });
}
```

- One function draws both charts.
- `type` is line or bar.

## Expected output

- Three cards show workouts, minutes and the usual effort
- A bar chart shows the minutes of the last four weeks
- A second chart shows the minutes for each area

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Add some data first. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. Why do we not count days in a row?

   <details><summary>Answer</summary>It pushes people to train when they are ill or tired.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. What is 13 // 7 in Python?

   <details><summary>Answer</summary>1</details>

---

Next: [Part 18](../part-18/README.md)
