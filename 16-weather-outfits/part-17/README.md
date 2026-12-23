# Part 17: Dashboard and charts

**Project:** Weather-Based Outfit Recommender | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show the user's plans with three numbers and two charts.

After this part you can:

- Calculate an average in Python
- Count the clothes that are suggested most
- Draw charts with Chart.js

## The idea in simple words

A shopkeeper looks at one page each evening: how many customers came and which shirt sold most. Our dashboard is that page for your wardrobe.

- **Aggregation:** Asking the database for an average, a count or a total.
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
5. Make 3 or more plans to see good charts.

## Files in this part

| File | Status |
|---|---|
| `outfits/services/stats.py` | new |
| `outfits/static/outfits/dashboard.js` | new |
| `outfits/static/outfits/style.css` | changed |
| `outfits/templates/outfits/base.html` | changed |
| `outfits/templates/outfits/dashboard.html` | new |
| `outfits/urls.py` | changed |
| `outfits/views.py` | changed |

## Code explained

### Calculate the numbers

`outfits/services/stats.py`

```python
plans = list(user.plans.select_related("city")[:20])
scores = [plan.outfits[0]["score"] if plan.outfits else 0 for plan in plans]
worn = Counter(
    item["name"] for plan in plans if plan.outfits for item in plan.outfits[0]["items"]
).most_common(6)
```

- We use only the last 20 plans.
- `Counter` counts every item of the best outfits.
- A plan without outfits counts as 0.

### Pass data safely

`outfits/templates/outfits/dashboard.html`

```html
{{ stats.score_chart|json_script:"score-data" }}
{{ stats.item_chart|json_script:"item-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`outfits/static/outfits/dashboard.js`

```text
function drawChart(canvasId, dataId, type, options) {
  const element = document.getElementById(dataId);
  if (!element) return;
  const data = JSON.parse(element.textContent);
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

- One function draws every chart.
- `type` is line, bar or doughnut.
- If the data is not on the page, nothing is drawn.

## Expected output

- Three cards show own items, plans and average score
- One chart shows the best score of each plan
- One chart shows the clothes suggested most

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Use the app a few times first, so there is data to draw. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does Counter do?

   <details><summary>Answer</summary>It counts how often each item appears.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. Why does the score axis go from 0 to 100?

   <details><summary>Answer</summary>So a small difference does not look big.</details>

---

Next: [Part 18](../part-18/README.md)
