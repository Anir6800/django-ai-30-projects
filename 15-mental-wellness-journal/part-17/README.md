# Part 17: Dashboard and charts

**Project:** Mental Wellness Journal | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show the last 30 days in three calm numbers and two charts, without goals or pressure.

After this part you can:

- Group values by day and weekday
- Send Python data to JavaScript safely
- Design numbers that do not judge

## The idea in simple words

A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.

- **Group by:** Put values with the same day together, then calculate.
- **Counter:** A Python tool that counts how often each item appears.
- **Kind design:** No points and no targets. A gap in the journal is never shown as a failure.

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
5. Add some invented entries on different days to test the charts.

## Files in this part

| File | Status |
|---|---|
| `journal/services/stats.py` | new |
| `journal/static/journal/dashboard.js` | new |
| `journal/static/journal/style.css` | changed |
| `journal/templates/journal/base.html` | changed |
| `journal/templates/journal/dashboard.html` | new |
| `journal/urls.py` | changed |
| `journal/views.py` | changed |

## Code explained

### Group the moods

`journal/services/stats.py`

```python
by_day, by_weekday = defaultdict(list), defaultdict(list)
for entry in entries:
    by_day[entry.date].append(entry.mood)
    by_weekday[entry.date.weekday()].append(entry.mood)
names = Counter(name for entry in entries for name in entry.feeling_names())
```

- One day can have more than one entry.
- `weekday()` gives 0 for Monday and 6 for Sunday.

### Pass data safely

`journal/templates/journal/dashboard.html`

```html
{{ stats.day_chart|json_script:"day-data" }}
{{ stats.weekday_chart|json_script:"weekday-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`journal/static/journal/dashboard.js`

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

- Three cards show entries, average mood and a common feeling
- A line chart shows the mood on the days you wrote
- A bar chart shows the average for each weekday

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Add entries from the last 30 days first. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| Days without entries show mood 0 | Leave them out. No entry does not mean a bad mood. |

## Quick quiz

1. Why do we not show how many days in a row someone wrote?

   <details><summary>Answer</summary>It creates pressure and guilt. Resting from writing is fine.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. Why is a day without an entry not shown as 0?

   <details><summary>Answer</summary>We do not know the mood of that day.</details>

---

Next: [Part 18](../part-18/README.md)
