# Part 05: Models and migrations

**Project:** Movie Mood Recommendation App | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create a database table for films using a Python class.

After this part you can:

- Write a Django model
- Choose the right field types
- Create and apply migrations

## The idea in simple words

Think of the board outside a cinema hall. Every film has the same boxes: title, language, length. The model is the empty board, and each saved film fills one board.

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

1. Write the `GENRES`, `MOODS` and `LANGUAGES` lists in `movies/models.py`.
2. Write the `Movie` class.
3. Run `python manage.py makemigrations`, then `python manage.py migrate`.
4. Open `python manage.py shell` and type `Movie.objects.create(title="The Slow Robot", minutes=88)`.
5. Type `Movie.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `movies/migrations/0001_initial.py` | new |
| `movies/models.py` | changed |

## Code explained

### Fixed lists

`movies/models.py`

```python
MOODS = [
    ("funny", "Funny"), ("exciting", "Exciting"), ("relaxing", "Relaxing"),
    ("emotional", "Emotional"), ("inspiring", "Inspiring"), ("romantic", "Romantic"),
    ("scary", "Scary"), ("thoughtful", "Thoughtful"),
]
```

- The first word is saved, the second is shown to people.
- With fixed words the program can compare your mood with a film.

### Numbers with limits

`movies/models.py`

```python
minutes = models.PositiveSmallIntegerField(
    validators=[MinValueValidator(1), MaxValueValidator(400)],
    help_text="Length of the film",
)
year = models.PositiveSmallIntegerField(
    null=True, blank=True, validators=[MinValueValidator(1888), MaxValueValidator(2100)],
)
```

- A film must have 1 to 400 minutes.
- `null=True` allows an empty year.
- The first known films are from about 1888.

### Text becomes a list

`movies/models.py`

```python
def mood_list(self):
    return [mood.strip() for mood in self.moods.split(",") if mood.strip()]
```

- `funny, relaxing` becomes a list with two moods.
- Every part of the app uses this one function.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying movies.0001_initial... OK`
- The shell shows `<QuerySet [<Movie: The Slow Robot>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: movies_movie` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `movies` is in `INSTALLED_APPS` and the file is saved. |
| `NOT NULL constraint failed: movies_movie.minutes` | Every film needs `minutes`. Add it to `create(...)`. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. What does choices do in a field?

   <details><summary>Answer</summary>It allows only values from a fixed list.</details>

---

Next: [Part 06](../part-06/README.md)
