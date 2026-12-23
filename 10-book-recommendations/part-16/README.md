# Part 16: Search, filters and pagination

**Project:** AI Book Recommendation Platform | **Day 16 of 20** | Slides: `lesson-16.pptx` | Task: `TASK.txt`

## Goal

Help readers find a book by word, genre and mood.

After this part you can:

- Search in several fields
- Combine filters
- Split a long list into pages

## The idea in simple words

Nobody walks along every shelf of a big library. You ask at the desk, go to the right section and read the labels. Search, filters and pages do the same work here.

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

Open http://127.0.0.1:8000/books/?genre=science in your browser.

## Build it yourself, step by step

1. Read `q`, `genre` and `mood` from `request.GET`.
2. Filter with `Q` objects.
3. Use `Paginator` with 6 books per page.
4. Create `_pagination.html`.
5. Add a status filter to the reading list.

## Files in this part

| File | Status |
|---|---|
| `books/templates/books/_pagination.html` | new |
| `books/templates/books/book_list.html` | changed |
| `books/templates/books/reading_list.html` | changed |
| `books/views.py` | changed |

## Code explained

### Search and filter together

`books/views.py`

```python
query = request.GET.get("q", "").strip()
genre = request.GET.get("genre", "")
mood = request.GET.get("mood", "")
if query:
    books = books.filter(Q(title__icontains=query) | Q(author__icontains=query)
                         | Q(description__icontains=query))
if genre in dict(GENRES):
    books = books.filter(genre=genre)
if mood in dict(MOODS):
    books = books.filter(moods__contains=mood)
```

- `|` between `Q` objects means OR.
- Each filter makes the list smaller.
- Only known genres are used.

### Cut into pages

`books/views.py`

```python
page = Paginator(books, 6).get_page(request.GET.get("page"))
context = {"page": page, "query": query, "genre": genre, "mood": mood,
           "genres": GENRES, "moods": MOODS}
return render(request, "books/book_list.html", context)
```

- Each page has 6 books.
- `get_page` also handles wrong page numbers safely.

### Page links

`books/templates/books/_pagination.html`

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

- Searching `doyle` shows two books
- `/books/` shows 6 books and page numbers below them
- The filters stay when you change the page

![Part 16 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Search is lost on page 2 | Use `{% querystring page=number %}` for the links. |
| `Invalid block tag 'querystring'` | You need Django 5.1 or newer. |
| The list is empty after the change | Loop over `page`, not `books`. |

## Quick quiz

1. Which method is used for a search form, GET or POST?

   <details><summary>Answer</summary>GET, because it only reads data and the link can be shared.</details>

2. What does icontains do?

   <details><summary>Answer</summary>It searches anywhere in the text and ignores upper/lower case.</details>

3. What does get_page do with page=9999?

   <details><summary>Answer</summary>It returns the last page and does not crash.</details>

---

Next: [Part 17](../part-17/README.md)
