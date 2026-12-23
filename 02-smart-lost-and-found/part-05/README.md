# Part 05: Models and migrations

**Project:** Smart Lost-and-Found Matcher | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create database tables for places and lost or found items using Python classes.

After this part you can:

- Write a Django model
- Limit a field to fixed choices
- Create and apply migrations

## The idea in simple words

A lost-and-found office has a register. Each page has the same columns: what, colour, place and date. A model decides those columns, and each saved item is one new row.

- **Model:** A Python class that becomes one database table.
- **Choices:** A fixed list of allowed values, so nobody writes blu or dark blue for blue.
- **ForeignKey:** A link to a row in another table. Each item points to one place.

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

1. Write both classes in `lostfound/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Place.objects.create(name="Library", area="Academic block")`.
5. Type `Place.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `lostfound/migrations/0001_initial.py` | new |
| `lostfound/models.py` | changed |

## Code explained

### The Place table

`lostfound/models.py`

```python
class Place(models.Model):
    name = models.CharField(max_length=60, unique=True)
    area = models.CharField(max_length=60, help_text="Example: Academic block")
```

- `unique=True` stops two places with the same name.
- `area` joins nearby places. We use it for matching on Day 13.

### The Item table

`lostfound/models.py`

```python
class Item(models.Model):
    kind = models.CharField(max_length=5, choices=KINDS)
    title = models.CharField(max_length=100, help_text="Example: Blue water bottle")
    category = models.CharField(max_length=20, choices=CATEGORIES)
    colour = models.CharField(max_length=10, choices=COLOURS, help_text="The main colour")
    place = models.ForeignKey(Place, on_delete=models.PROTECT)
    date = models.DateField(help_text="The day it was lost or found")
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
```

- One table holds both lost and found items. `kind` tells them apart.
- `choices` gives a dropdown and keeps the data clean.
- `PROTECT` stops us from deleting a place that is in use.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying lostfound.0001_initial... OK`
- The shell shows `<QuerySet [<Place: Library>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: lostfound_place` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `lostfound` is in `INSTALLED_APPS` and the file is saved. |
| `UNIQUE constraint failed` | A place with that name already exists. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Why do we use choices for the colour?

   <details><summary>Answer</summary>Everyone picks from the same list, so the app can compare colours.</details>

3. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

---

Next: [Part 06](../part-06/README.md)
