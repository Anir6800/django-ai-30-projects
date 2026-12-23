# Part 17: Dashboard and charts

**Project:** Movie Mood Recommendation App | **Day 17 of 21** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show the user's film habits with four numbers and two charts.

After this part you can:

- Calculate an average and a sum in the database
- Count films by genre
- Draw charts with Chart.js

## The idea in simple words

A cricket scoreboard does not show every ball again. It shows runs, overs and wickets in one look. Our dashboard is the scoreboard of your film evenings.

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
5. Mark 3 films as watched and pick films twice to see good charts.

## Files in this part

| File | Status |
|---|---|
| `movies/services/stats.py` | new |
| `movies/static/movies/dashboard.js` | new |
| `movies/static/movies/style.css` | changed |
| `movies/templates/movies/base.html` | changed |
| `movies/templates/movies/dashboard.html` | new |
| `movies/urls.py` | changed |
| `movies/views.py` | changed |

## Code explained

### Calculate the numbers

`movies/services/stats.py`

```python
watched = user.watchlist.filter(status="watched").select_related("movie")
totals = watched.aggregate(rating=Avg("rating"), minutes=Sum("movie__minutes"))
genres = Counter(item.movie.get_genre_display() for item in watched).most_common()
moods = Counter(mood for pick in user.picks.all() for mood in pick.moods)
```

- `Sum` can follow a link: `movie__minutes` reads the film's length.
- `Avg` ignores films without a rating.

### Pass data safely

`movies/templates/movies/dashboard.html`

```html
{{ stats.genre_chart|json_script:"genre-data" }}
{{ stats.mood_chart|json_script:"mood-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`movies/static/movies/dashboard.js`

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

- Four cards show films, hours, average rating and films to watch
- One chart shows your genres
- One chart shows the moods you ask for

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Use the app a few times first, so there is data to draw. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does Sum do?

   <details><summary>Answer</summary>It adds numbers in the database.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. What does movie__minutes mean?

   <details><summary>Answer</summary>Follow the link to the film and read its minutes.</details>

---

Next: [Part 18](../part-18/README.md)
