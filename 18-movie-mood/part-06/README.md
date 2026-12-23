# Part 06: Admin panel and sample data

**Project:** Movie Mood Recommendation App | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

## Goal

Manage your films in Django's admin panel and fill the list with one command.

After this part you can:

- Create an admin user
- Register a model in the admin
- Write a custom management command

## The idea in simple words

The admin panel is the office behind the cinema hall. Guests see only the screen. The manager in the office changes the list of films.

- **Admin site:** A ready website from Django for managing your tables.
- **Management command:** Your own `python manage.py something` command.
- **Invented data:** All sample films are made up. If a real film has the same name, it is by chance.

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

1. Register `Movie` in `movies/admin.py`.
2. Create the folders `movies/management/commands/`, each with an empty `__init__.py`.
3. Write `seed_demo.py` with one line for each film.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `movies/admin.py` | changed |
| `movies/management/__init__.py` | new |
| `movies/management/commands/__init__.py` | new |
| `movies/management/commands/seed_demo.py` | new |

## Code explained

### Show films in the admin

`movies/admin.py`

```python
@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ["title", "genre", "moods", "language", "minutes"]
    list_filter = ["genre", "language"]
    search_fields = ["title", "description"]
```

- `list_display` chooses the columns.
- `list_filter` adds filters on the right.
- `search_fields` adds a search box.

### Add the sample data

`movies/management/commands/seed_demo.py`

```python
def handle(self, *args, **options):
    for line in MOVIES.strip().splitlines():
        parts = [part.strip() for part in line.split("|")]
        title, genre, moods, language, minutes, year, text = parts
        Movie.objects.get_or_create(title=title, defaults={
            "genre": genre, "moods": moods, "language": language,
            "minutes": minutes, "year": year, "description": text,
        })
```

- One text line becomes one film.
- `get_or_create` avoids duplicate rows.

## Expected output

- The terminal prints `Ready: 24 films, 11 genres`
- Films are listed in the admin
- Running the command again does not make duplicates

![Part 6 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Unknown command: 'seed_demo'` | Check the folder names and both `__init__.py` files. |
| Password is not visible while typing | This is normal. Type it and press Enter. |
| `not enough values to unpack` | Each line needs six `|` signs. |

## Quick quiz

1. Which command creates an admin user?

   <details><summary>Answer</summary>python manage.py createsuperuser</details>

2. What does get_or_create do?

   <details><summary>Answer</summary>It returns the row if it exists; otherwise it creates it.</details>

3. Are the sample films real?

   <details><summary>Answer</summary>No. They are invented for this course.</details>

---

Next: [Part 07](../part-07/README.md)
