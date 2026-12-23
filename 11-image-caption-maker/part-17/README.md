# Part 17: Dashboard and charts

**Project:** Image Caption and Hashtag Maker | **Day 17 of 20** | Slides: `lesson-17.pptx` | Task: `TASK.txt`

## Goal

Show the user's posts, moods and favourite hashtags with three numbers and two charts.

After this part you can:

- Count words with Counter
- Send Python data to JavaScript safely
- Draw charts with Chart.js

## The idea in simple words

A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.

- **Counter:** A Python tool that counts how often each item appears.
- **annotate:** Adds a calculated value to each group, such as the number of posts per mood.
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
5. Make 3 or more posts to see good charts.

## Files in this part

| File | Status |
|---|---|
| `captions/services/stats.py` | new |
| `captions/static/captions/dashboard.js` | new |
| `captions/static/captions/style.css` | changed |
| `captions/templates/captions/base.html` | changed |
| `captions/templates/captions/dashboard.html` | new |
| `captions/urls.py` | changed |
| `captions/views.py` | changed |

## Code explained

### Count moods and hashtags

`captions/services/stats.py`

```python
posts = user.posts.all()
moods = posts.values("mood").annotate(total=Count("id")).order_by("-total")
names = dict(MOODS)
tags = Counter(tag for post in posts for tag in post.hashtags.split())
top = tags.most_common(6)
```

- `annotate` counts the posts of each mood in the database.
- `split()` cuts the hashtag text into single tags.
- `Counter` counts them.

### Pass data safely

`captions/templates/captions/dashboard.html`

```html
{{ stats.tag_chart|json_script:"tag-data" }}
{{ stats.mood_chart|json_script:"mood-data" }}
```

- `json_script` puts the data in the page as safe JSON.
- Never build JavaScript by joining user text.

### Draw a chart

`captions/static/captions/dashboard.js`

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

- Three cards show posts, posts with a caption and suggestions
- One chart shows your most used hashtags
- The other chart shows your moods

![Part 17 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Charts are empty | Make some posts with hashtags first. Sample posts are not counted. |
| `Chart is not defined` | Load the Chart.js link before `dashboard.js`. |
| The chart keeps growing | Put the canvas in a box with a fixed height. |

## Quick quiz

1. What does Counter do?

   <details><summary>Answer</summary>It counts how often each item appears.</details>

2. Why use json_script?

   <details><summary>Answer</summary>It passes data to JavaScript safely.</details>

3. Why does the dashboard not show the sample posts?

   <details><summary>Answer</summary>It starts from user.posts, so it counts only your own posts.</details>

---

Next: [Part 18](../part-18/README.md)
