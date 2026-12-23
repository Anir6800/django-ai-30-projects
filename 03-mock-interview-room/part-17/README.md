# Part 17: Dashboard and charts

**Project:** AI Mock Interview Room | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show the student's progress with three numbers and two charts.

After this part you can:

- Calculate average and best score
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
5. Finish 3 or more interviews to see good charts.

## Files in this part

| File | Status |
|---|---|
| `interview/services/stats.py` | new |
| `interview/static/interview/dashboard.js` | new |
| `interview/static/interview/style.css` | changed |
| `interview/templates/interview/base.html` | changed |
| `interview/templates/interview/dashboard.html` | new |
| `interview/urls.py` | changed |
| `interview/views.py` | changed |

## Code explained

### Calculate the numbers

`interview/services/stats.py`

```python
interviews = user.interviews.filter(finished_at__isnull=False).select_related("role")
totals = interviews.aggregate(average=Avg("score"), best=Max("score"))
recent = list(interviews[:10])[::-1]  # the last 10 interviews, oldest first
answers = Answer.objects.filter(interview__in=interviews)
counter = Counter(point for answer in answers for point in answer.missed)
top = counter.most_common(6)
```

- Only finished interviews are used.
- `aggregate` does the maths in the database.
- `Counter` finds the points missed most often.

### Pass data safely

`interview/templates/interview/dashboard.html`

```html
{{ stats.line_chart|json_script:"line-data" }}
{{ stats.bar_chart|json_script:"bar-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`interview/static/interview/dashboard.js`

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

- Three cards show total, average and best score
- A line chart shows your scores
- A bar chart shows the points you miss most

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Save some results first. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does Avg do?

   <details><summary>Answer</summary>It calculates the average in the database.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. Which chart is better for progress over time?

   <details><summary>Answer</summary>A line chart.</details>

---

Next: [Part 18](../part-18/README.md)
