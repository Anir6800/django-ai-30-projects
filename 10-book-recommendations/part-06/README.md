# Part 06: Admin panel and sample data

**Project:** AI Book Recommendation Platform | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

## Goal

Manage your books in Django's admin panel and fill the library with one command.

After this part you can:

- Create an admin user
- Register a model in the admin
- Write a custom management command

## The idea in simple words

The admin panel is the desk of the librarian. Readers walk between the shelves, but only the librarian adds new books and corrects the cards.

- **Admin site:** A ready website from Django for managing your tables.
- **Management command:** Your own `python manage.py something` command.
- **Public domain:** Very old works that everyone may use. We still write the descriptions ourselves.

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
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/admin/ in your browser.

## Build it yourself, step by step

1. Register `Book` in `books/admin.py`.
2. Create the folders `books/management/commands/`, each with an empty `__init__.py`.
3. Write `seed_demo.py` with one line for each book.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `books/admin.py` | changed |
| `books/management/__init__.py` | new |
| `books/management/commands/__init__.py` | new |
| `books/management/commands/seed_demo.py` | new |

## Code explained

### Show books in the admin

`books/admin.py`

```python
@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ["title", "author", "genre", "moods", "year"]
    list_filter = ["genre"]
    search_fields = ["title", "author", "description"]
```

- `list_display` chooses the columns.
- `list_filter` adds a filter on the right.
- `search_fields` adds a search box.

### Add the sample data

`books/management/commands/seed_demo.py`

```python
def handle(self, *args, **options):
    for line in BOOKS.strip().splitlines():
        title, author, genre, moods, year, text = [x.strip() for x in line.split("|")]
        Book.objects.get_or_create(title=title, defaults={
            "author": author, "genre": genre, "moods": moods,
            "year": year or None, "description": text,
        })
```

- One text line becomes one book.
- `get_or_create` avoids duplicate rows.
- `year or None` saves an empty year as no value.

## Expected output

- The terminal prints `Ready: 24 books, 9 genres`
- Books are listed in the admin
- Running the command again does not make duplicates

![Part 6 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Unknown command: 'seed_demo'` | Check the folder names and both `__init__.py` files. |
| Password is not visible while typing | This is normal. Type it and press Enter. |
| `not enough values to unpack` | Each line needs five `|` signs, even when a part is empty. |

## Quick quiz

1. Which command creates an admin user?

   <details><summary>Answer</summary>python manage.py createsuperuser</details>

2. What does get_or_create do?

   <details><summary>Answer</summary>It returns the row if it exists; otherwise it creates it.</details>

3. Why do we write our own descriptions?

   <details><summary>Answer</summary>The text on a book cover belongs to the publisher.</details>

---

Next: [Part 07](../part-07/README.md)
