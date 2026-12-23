# Part 07: List and detail pages

**Project:** Movie Mood Recommendation App | **Day 7 of 21** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read films from the database and show them on a list page and a detail page.

After this part you can:

- Read rows with the ORM
- Use a number in the URL
- Return a proper 404 page when nothing is found

## The idea in simple words

The list page is the wall of posters in a cinema hall. The detail page is when you stop at one poster and read everything. The number (pk) is the screen number on your ticket.

- **ORM:** Django's way to talk to the database using Python, not SQL.
- **Primary key (pk):** A unique number for every row.
- **404:** The web's answer for `this page does not exist`.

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

Open http://127.0.0.1:8000/movies/ in your browser.

## Build it yourself, step by step

1. Write `movie_list` and `movie_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `movie_list.html` and `movie_detail.html`.
4. Add a Films link to the menu.

## Files in this part

| File | Status |
|---|---|
| `movies/static/movies/style.css` | changed |
| `movies/templates/movies/base.html` | changed |
| `movies/templates/movies/home.html` | changed |
| `movies/templates/movies/movie_detail.html` | new |
| `movies/templates/movies/movie_list.html` | new |
| `movies/urls.py` | changed |
| `movies/views.py` | changed |

## Code explained

### Two database views

`movies/views.py`

```python
def movie_list(request):
    movies = Movie.objects.all()
    return render(request, "movies/movie_list.html", {"movies": movies})


def movie_detail(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    return render(request, "movies/movie_detail.html", {"movie": movie})
```

- `objects.all()` reads every film.
- `get_object_or_404` finds one film or shows a 404.

### A URL with a number

`movies/urls.py`

```python
path("movies/", views.movie_list, name="movie_list"),
path("movies/<int:pk>/", views.movie_detail, name="movie_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show one film

`movies/templates/movies/movie_detail.html`

```html
<h1 class="h3">{{ movie.title }}</h1>
<p class="text-secondary">
  {{ movie.get_genre_display }} | {{ movie.get_language_display }}
  | {{ movie.minutes }} minutes
  {% if movie.year %}| {{ movie.year }}{% endif %}
</p>
```

- `get_language_display` shows Hindi, not the saved code hi.
- `{% if %}` hides the year when it is empty.

## Expected output

- `/movies/` shows 24 film cards
- Read more opens the full film with its moods
- `/movies/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'movie_detail' movie.pk %}`. |
| `movie_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
