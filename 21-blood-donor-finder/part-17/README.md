# Part 17: Dashboard and charts

**Project:** Blood Donor Finder | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show how many donors can give today and how your requests are going.

After this part you can:

- Count items with Counter
- Send Python data to JavaScript safely
- Draw charts with Chart.js

## The idea in simple words

A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.

- **Counter:** A Python tool that counts how often each item appears.
- **json_script:** A safe way to give Python data to JavaScript.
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
5. Send a few requests to see the second chart.

## Files in this part

| File | Status |
|---|---|
| `donors/services/stats.py` | new |
| `donors/static/donors/dashboard.js` | new |
| `donors/static/donors/style.css` | changed |
| `donors/templates/donors/base.html` | changed |
| `donors/templates/donors/dashboard.html` | new |
| `donors/urls.py` | changed |
| `donors/views.py` | changed |

## Code explained

### Count the donors

`donors/services/stats.py`

```python
listed = Donor.objects.visible_to(user).filter(available=True)
ready = Counter(donor.blood_group for donor in listed if can_donate_by(donor, today))
requests = ContactRequest.objects.filter(need__owner=user)
answers = Counter(requests.values_list("status", flat=True))
```

- We count only donors who may give today.
- The same `can_donate_by` rule is used for matching.

### Pass data safely

`donors/templates/donors/dashboard.html`

```html
{{ stats.group_chart|json_script:"group-data" }}
{{ stats.answer_chart|json_script:"answer-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`donors/static/donors/dashboard.js`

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

- Three cards show donors, needs and accepted requests
- One chart shows donors for each blood group
- One chart shows the answers to your requests

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The second chart is empty | Ask a donor first. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does Counter do?

   <details><summary>Answer</summary>It counts how often each item appears.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. Does the chart show who the donors are?

   <details><summary>Answer</summary>No. It shows only totals, so nobody can be recognised.</details>

---

Next: [Part 18](../part-18/README.md)
