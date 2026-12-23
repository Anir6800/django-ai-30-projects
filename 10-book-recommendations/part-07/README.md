# Part 07: List and detail pages

**Project:** AI Book Recommendation Platform | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read books from the database and show them on a list page and a detail page.

After this part you can:

- Read rows with the ORM
- Use a number in the URL
- Return a proper 404 page when nothing is found

## The idea in simple words

The list page is a library shelf where you see only the backs of the books. The detail page is when you pull one out and read the cover. The number (pk) is the sticker on the book.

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

Open http://127.0.0.1:8000/books/ in your browser.

## Build it yourself, step by step

1. Write `book_list` and `book_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `book_list.html` and `book_detail.html`.
4. Add a Books link to the menu.

## Files in this part

| File | Status |
|---|---|
| `books/templates/books/base.html` | changed |
| `books/templates/books/book_detail.html` | new |
| `books/templates/books/book_list.html` | new |
| `books/templates/books/home.html` | changed |
| `books/urls.py` | changed |
| `books/views.py` | changed |

## Code explained

### Two database views

`books/views.py`

```python
def book_list(request):
    books = Book.objects.all()
    return render(request, "books/book_list.html", {"books": books})


def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    return render(request, "books/book_detail.html", {"book": book})
```

- `objects.all()` reads every book.
- `get_object_or_404` finds one book or shows a 404.

### A URL with a number

`books/urls.py`

```python
path("books/", views.book_list, name="book_list"),
path("books/<int:pk>/", views.book_detail, name="book_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show one book

`books/templates/books/book_detail.html`

```html
<h1 class="h3">{{ book.title }}</h1>
<p class="text-secondary">
  {{ book.author|default:"Unknown author" }} | {{ book.get_genre_display }}
  {% if book.year %}| First published {{ book.year }}{% endif %}
</p>
```

- `get_genre_display` shows Science fiction, not the saved word science.
- `{% if %}` hides the year when it is empty.

## Expected output

- `/books/` shows 24 book cards
- Read more opens the full book with its moods
- `/books/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'book_detail' book.pk %}`. |
| `book_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
