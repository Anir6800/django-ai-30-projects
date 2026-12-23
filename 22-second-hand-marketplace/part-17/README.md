# Part 17: Dashboard and charts

**Project:** Second-Hand Product Marketplace | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show sellers their products, offers and practice sales, plus the average price of each category.

After this part you can:

- Use Count, Sum and Avg
- Send Python data to JavaScript safely
- Draw charts with Chart.js

## The idea in simple words

A shop owner looks at one page in the notebook every evening: items left, items sold and money earned. The dashboard is this page.

- **aggregate:** One answer for all rows, such as the sum of all sales.
- **annotate:** One answer for each group, such as the average price of each category.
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
5. Make some offers with two users to see good charts.

## Files in this part

| File | Status |
|---|---|
| `market/services/stats.py` | new |
| `market/static/market/dashboard.js` | new |
| `market/static/market/style.css` | changed |
| `market/templates/market/base.html` | changed |
| `market/templates/market/dashboard.html` | new |
| `market/urls.py` | changed |
| `market/views.py` | changed |

## Code explained

### Average price of each category

`market/services/stats.py`

```python
prices = Product.objects.exclude(status="sold").values("category__name")
prices = prices.annotate(average=Avg("price")).order_by("-average")
```

- `values("category__name")` makes one group for each category.
- `Avg("price")` finds the average in the group.

### Pass data safely

`market/templates/market/dashboard.html`

```html
{{ stats.offer_chart|json_script:"offer-data" }}
{{ stats.price_chart|json_script:"price-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`market/static/market/dashboard.js`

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
- The box around the canvas has a fixed height.

## Expected output

- Four cards show products, offers to answer, sold items and practice sales
- One chart shows your offers by status
- One chart shows the average price of each category

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The money card shows None | `Sum` gives `None` for zero rows. Write `or 0` after it. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What is the difference between aggregate and annotate?

   <details><summary>Answer</summary>aggregate gives one answer for all rows; annotate gives one for each group.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. Why do we write practice next to the money?

   <details><summary>Answer</summary>No real money was moved, and the user must know this.</details>

---

Next: [Part 18](../part-18/README.md)
