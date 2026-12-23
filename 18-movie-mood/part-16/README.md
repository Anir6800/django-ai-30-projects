# Part 16: Search, filters and pagination

**Project:** Movie Mood Recommendation App | **Day 16 of 21** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help users find a film by word, genre, language and mood.

After this part you can:

- Search in several fields
- Combine filters
- Split a long list into pages

## The idea in simple words

A ticket website has hundreds of films. You choose your language, then a type, and only a few posters stay. Our filters do the same work.

- **Query string:** The part of an address after `?`, such as `?q=rain&page=2`.
- **icontains:** Finds text anywhere and ignores capital letters.
- **Paginator:** Django's tool that cuts a long list into pages.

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

Open http://127.0.0.1:8000/movies/?language=ta in your browser.

## Build it yourself, step by step

1. Read `q`, `genre`, `language` and `mood` from `request.GET`.
2. Filter with `Q` objects.
3. Use `Paginator` with 6 films per page.
4. Create `_pagination.html`.
5. Add a status filter to the watchlist.

## Files in this part

| File | Status |
|---|---|
| `movies/templates/movies/_pagination.html` | new |
| `movies/templates/movies/movie_list.html` | changed |
| `movies/templates/movies/watchlist.html` | changed |
| `movies/views.py` | changed |

## Code explained

### Search and filter together

`movies/views.py`

```python
if query:
    movies = movies.filter(Q(title__icontains=query) | Q(description__icontains=query))
if genre in dict(GENRES):
    movies = movies.filter(genre=genre)
if language in dict(LANGUAGES):
    movies = movies.filter(language=language)
if mood in dict(MOODS):
    movies = movies.filter(moods__contains=mood)
```

- `|` between `Q` objects means OR.
- Each filter makes the list smaller.
- Only known words are used.

### Pages and dropdowns

`movies/views.py`

```python
page = Paginator(movies, 6).get_page(request.GET.get("page"))
filters = [
    ("genre", "All genres", GENRES, genre),
    ("language", "All languages", LANGUAGES, language),
    ("mood", "All moods", MOODS, mood),
]
```

- Each page has 6 films.
- One list describes all three dropdowns, so the HTML is written only once.

### Page links

`movies/templates/movies/_pagination.html`

```html
{% for number in page.paginator.page_range %}
<li class="page-item {% if number == page.number %}active{% endif %}">
  <a class="page-link" href="{% querystring page=number %}">{{ number }}</a>
</li>
{% endfor %}
```

- `{% querystring %}` changes only the page number.
- The search word and filters stay in the address.

## Expected output

- Searching `kolkata` shows Tramline Serenade
- `/movies/` shows 6 films and page numbers below them
- The filters stay when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `movies`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does icontains do?

   <details><summary>Answer</summary>It searches anywhere in the text and ignores upper/lower case.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
