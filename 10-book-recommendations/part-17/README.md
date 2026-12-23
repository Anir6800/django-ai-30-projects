# Part 17: Dashboard and charts

**Project:** AI Book Recommendation Platform | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show the reader's habits with three numbers and two charts.

After this part you can:

- Calculate an average in the database
- Count books by genre
- Draw charts with Chart.js

## The idea in simple words

At the end of the year you look at your report card. You do not read every answer sheet again. One page tells you where you are strong.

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
5. Rate 3 or more books to see good charts.

## Files in this part

| File | Status |
|---|---|
| `books/services/stats.py` | new |
| `books/static/books/dashboard.js` | new |
| `books/static/books/style.css` | changed |
| `books/templates/books/base.html` | changed |
| `books/templates/books/dashboard.html` | new |
| `books/urls.py` | changed |
| `books/views.py` | changed |

## Code explained

### Calculate the numbers

`books/services/stats.py`

```python
finished = user.readings.filter(status="finished").select_related("book")
average = finished.aggregate(value=Avg("rating"))["value"] or 0
genres = Counter(reading.book.get_genre_display() for reading in finished).most_common()
ratings = Counter(reading.rating for reading in finished if reading.rating)
```

- `aggregate` does the maths in the database. Books without a rating are ignored.
- `Counter` counts the books of each genre.

### Pass data safely

`books/templates/books/dashboard.html`

```html
{{ stats.genre_chart|json_script:"genre-data" }}
{{ stats.rating_chart|json_script:"rating-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`books/static/books/dashboard.js`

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

- Three cards show finished books, average rating and books to read
- One chart shows your genres
- One chart shows how many stars you give

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Use the app a few times first, so there is data to draw. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does Avg do?

   <details><summary>Answer</summary>It calculates the average in the database.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. Why do we show all five star values, even with 0 books?

   <details><summary>Answer</summary>So the chart always has the same shape and is easy to compare.</details>

---

Next: [Part 18](../part-18/README.md)
