# Part 17: Dashboard and charts

**Project:** Pet Care Assistant | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show how well you care for your pets with numbers and charts.

After this part you can:

- Count rows for each day
- Send Python data to JavaScript safely
- Draw charts with Chart.js

## The idea in simple words

A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.

- **Counter:** A Python tool that counts how often each item appears.
- **Empty days:** A day without work must still be in the chart, with the value 0.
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
5. Mark 3 or more reminders as done to see good charts.

## Files in this part

| File | Status |
|---|---|
| `pets/services/stats.py` | new |
| `pets/static/pets/dashboard.js` | new |
| `pets/static/pets/style.css` | changed |
| `pets/templates/pets/base.html` | changed |
| `pets/templates/pets/dashboard.html` | new |
| `pets/urls.py` | changed |
| `pets/views.py` | changed |

## Code explained

### Count the work of 14 days

`pets/services/stats.py`

```python
first_day = timezone.localdate() - timedelta(days=DAYS - 1)
days = [first_day + timedelta(days=number) for number in range(DAYS)]
logs = CareLog.objects.filter(pet__owner=user, done_at__date__gte=first_day)
by_day = Counter(timezone.localtime(log.done_at).date() for log in logs)
by_kind = Counter(log.kind for log in logs)
```

- `days` has all 14 days, also the empty ones.
- `Counter` returns 0 for a day without work.

### Pass data safely

`pets/templates/pets/dashboard.html`

```html
{{ stats.day_chart|json_script:"day-data" }}
{{ stats.kind_chart|json_script:"kind-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`pets/static/pets/dashboard.js`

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

- Three cards show pets, overdue work and finished work
- One chart shows the last 14 days
- One chart shows the kinds of work

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Mark a reminder as done first. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| Work done at night is on the wrong day | Use `timezone.localtime` before you take the date. |

## Quick quiz

1. What does Counter return for a missing key?

   <details><summary>Answer</summary>0</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. Why do we show days with 0 jobs?

   <details><summary>Answer</summary>Without them, the chart hides the days when we forgot the work.</details>

---

Next: [Part 18](../part-18/README.md)
