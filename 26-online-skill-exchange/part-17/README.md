# Part 17: Dashboard and charts

**Project:** Online Skill Exchange | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show your exchanges in three numbers, and two charts with demand and supply for your skills.

After this part you can:

- Count connected rows with annotate
- Send Python data to JavaScript safely
- Draw charts with Chart.js

## The idea in simple words

A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.

- **annotate:** Adds a calculated value, such as a count, to every row.
- **Demand and supply:** Demand: who wants a skill. Supply: who can teach it.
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
5. Send a request and open the dashboard.

## Files in this part

| File | Status |
|---|---|
| `exchange/services/stats.py` | new |
| `exchange/static/exchange/dashboard.js` | new |
| `exchange/static/exchange/style.css` | changed |
| `exchange/templates/exchange/base.html` | changed |
| `exchange/templates/exchange/dashboard.html` | new |
| `exchange/urls.py` | changed |
| `exchange/views.py` | changed |

## Code explained

### One function for both charts

`exchange/services/stats.py`

```python
def count_people(skills, link, user):
    """How many other open students teach (or want) each skill."""
    others = Q(**{f"{link}__is_open": True}) & ~Q(**{f"{link}__user": user})
    rows = skills.annotate(people=Count(link, filter=others, distinct=True))
    return {"labels": [s.name for s in rows], "values": [s.people for s in rows]}
```

- `link` is `teachers` or `learners`.
- Hidden profiles and you yourself are not counted.

### Pass data safely

`exchange/templates/exchange/dashboard.html`

```html
{{ stats.learner_chart|json_script:"learner-data" }}
{{ stats.teacher_chart|json_script:"teacher-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`exchange/static/exchange/dashboard.js`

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

- Three cards show requests, active exchanges and messages
- One chart shows who wants the skills you teach
- One chart shows who teaches the skills you want

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Add some data first. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does annotate do?

   <details><summary>Answer</summary>It adds a calculated value to every row.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. Many want a skill, but nobody teaches it. What does this tell you?

   <details><summary>Answer</summary>A student who learns to teach it will easily find partners.</details>

---

Next: [Part 18](../part-18/README.md)
