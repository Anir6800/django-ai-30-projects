# Part 17: Dashboard and charts

**Project:** Digital Recipe Notebook | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show favourite dishes and the most used foods with three numbers and two charts.

After this part you can:

- Count rows in linked tables
- Find the most common items
- Draw charts with Chart.js

## The idea in simple words

At the end of the month a family looks at the milk diary and the grocery bills. One look shows what the family eats most. Our dashboard is that one look.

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
5. Plan some meals and save a list to see good charts.

## Files in this part

| File | Status |
|---|---|
| `notebook/services/stats.py` | new |
| `notebook/static/notebook/dashboard.js` | new |
| `notebook/static/notebook/style.css` | changed |
| `notebook/templates/notebook/base.html` | changed |
| `notebook/templates/notebook/dashboard.html` | new |
| `notebook/urls.py` | changed |
| `notebook/views.py` | changed |

## Code explained

### Count dishes and foods

`notebook/services/stats.py`

```python
meals = user.planned_meals.select_related("recipe")
dishes = Counter(meal.recipe.title for meal in meals)
items = ShoppingItem.objects.filter(shopping_list__owner=user)
names = {word_key(item.name): item.name for item in items}
foods = Counter(word_key(item.name) for item in items)
total, bought = items.count(), items.filter(done=True).count()
```

- `Counter` counts how often each dish is planned.
- `shopping_list__owner` follows the link to the owner.

### Pass data safely

`notebook/templates/notebook/dashboard.html`

```html
{{ stats.dish_chart|json_script:"dish-data" }}
{{ stats.food_chart|json_script:"food-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`notebook/static/notebook/dashboard.js`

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

- Three cards show recipes, planned meals and bought items
- One chart shows the dishes you plan most
- One chart shows the foods on most lists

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

3. Why do we check total before dividing?

   <details><summary>Answer</summary>Dividing by zero would crash the page for a new user.</details>

---

Next: [Part 18](../part-18/README.md)
