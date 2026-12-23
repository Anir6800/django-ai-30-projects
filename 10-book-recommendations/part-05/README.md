# Part 05: Models and migrations

**Project:** AI Book Recommendation Platform | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create a database table for books using a Python class.

After this part you can:

- Write a Django model
- Choose the right field types
- Create and apply migrations

## The idea in simple words

A library keeps one card for each book. Every card has the same boxes: title, author, type. The model is the empty card, and each saved book is one filled card.

- **Model:** A Python class that becomes one database table.
- **Field:** One column, such as short text, long text or a number.
- **Migration:** A saved list of database changes that Django can apply.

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
python manage.py shell
```

Open http://127.0.0.1:8000/ in your browser.

## Build it yourself, step by step

1. Write the `GENRES` and `MOODS` lists in `books/models.py`.
2. Write the `Book` class.
3. Run `python manage.py makemigrations`, then `python manage.py migrate`.
4. Open `python manage.py shell` and type `Book.objects.create(title="The Jungle Book")`.
5. Type `Book.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `books/migrations/0001_initial.py` | new |
| `books/models.py` | changed |

## Code explained

### Fixed lists

`books/models.py`

```python
GENRES = [
    ("adventure", "Adventure"), ("mystery", "Mystery"), ("science", "Science fiction"),
    ("fantasy", "Fantasy"), ("horror", "Horror"), ("romance", "Romance"),
    ("family", "Family story"), ("humour", "Humour"), ("ideas", "Poetry and ideas"),
]
MOODS = [
    ("exciting", "Exciting"), ("dark", "Dark"), ("funny", "Funny"), ("warm", "Warm"),
    ("calm", "Calm"), ("thoughtful", "Thoughtful"), ("magical", "Magical"),
]
```

- The first word is saved, the second is shown to people.
- With fixed words we can compare two books easily.

### The Book table

`books/models.py`

```python
class Book(models.Model):
    title = models.CharField(max_length=120)
    author = models.CharField(max_length=120, blank=True)
    genre = models.CharField(max_length=20, choices=GENRES, default="adventure")
    moods = models.CharField(
        max_length=100, blank=True, help_text="Separated by commas. Example: warm, funny",
    )
    year = models.PositiveSmallIntegerField(
        null=True, blank=True, help_text="First published. Leave empty if not known.",
    )
    description = models.TextField(blank=True)
```

- `choices` allows only genres from our list.
- `null=True` is for numbers that may be empty. Very old books have no exact year.

### Text becomes a list

`books/models.py`

```python
def mood_list(self):
    return [mood.strip() for mood in self.moods.split(",") if mood.strip()]
```

- `warm, funny` becomes a list with two moods.
- Every part of the app uses this one function.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying books.0001_initial... OK`
- The shell shows `<QuerySet [<Book: The Jungle Book>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: books_book` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `books` is in `INSTALLED_APPS` and the file is saved. |
| The shell shows `<Book: Book object (1)>` | Write the `__str__` method and restart the shell. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. What does choices do in a field?

   <details><summary>Answer</summary>It allows only values from a fixed list.</details>

---

Next: [Part 06](../part-06/README.md)
