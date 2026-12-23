# Part 17: Dashboard and charts

**Project:** Skill-Based Team Finder | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show the progress of your team search with three numbers and two charts.

After this part you can:

- Count rows by status
- Send Python data to JavaScript safely
- Draw charts with Chart.js

## The idea in simple words

A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.

- **Aggregation:** Asking the database for a count, average or total.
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
5. Add an idea and send 2 or more invites to see good charts.

## Files in this part

| File | Status |
|---|---|
| `teams/services/stats.py` | new |
| `teams/static/teams/dashboard.js` | new |
| `teams/static/teams/style.css` | changed |
| `teams/templates/teams/base.html` | changed |
| `teams/templates/teams/dashboard.html` | new |
| `teams/urls.py` | changed |
| `teams/views.py` | changed |

## Code explained

### Skills still missing

`teams/services/stats.py`

```python
missing = Counter(name for idea in ideas for name in idea.missing_skills())
skills = [name for name, _ in missing.most_common(6)]
people = Counter(
    Profile.objects.filter(is_open=True).exclude(user=user)
    .values_list("skills__name", flat=True)
)
```

- `Counter` finds the skills your ideas miss most often.
- Then we count the open students who have each skill.

### Pass data safely

`teams/templates/teams/dashboard.html`

```html
{{ stats.status_chart|json_script:"status-data" }}
{{ stats.skill_chart|json_script:"skill-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`teams/static/teams/dashboard.js`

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

- Three cards show ideas, invites and teammates
- One chart shows the answers to your invites
- One chart shows how many students have each missing skill

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Add some data first. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does Counter do?

   <details><summary>Answer</summary>It counts how often each item appears.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. A skill has 0 students in the chart. What can you do?

   <details><summary>Answer</summary>Learn it yourself, or change the idea so it is not needed.</details>

---

Next: [Part 18](../part-18/README.md)
