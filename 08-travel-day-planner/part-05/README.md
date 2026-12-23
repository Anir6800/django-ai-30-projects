# Part 05: Models and migrations

**Project:** AI Travel Day Planner | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create a database table for places, with their position, ticket price and opening hours.

After this part you can:

- Write a Django model
- Choose the right field types
- Create and apply migrations

## The idea in simple words

A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved place is one new row.

- **Model:** A Python class that becomes one database table.
- **Latitude and longitude:** Two numbers that give a position on the Earth, like a cricket pitch marked by row and column.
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

1. Write both classes in `travel/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Place.objects.create(name="Law Garden", city="Ahmedabad", lat=23.027, lng=72.56)`.
5. Type `Place.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `travel/migrations/0001_initial.py` | new |
| `travel/models.py` | changed |

## Code explained

### A fixed list of choices

`travel/models.py`

```python
class Interest(models.TextChoices):
    HISTORY = "history", "History"
    NATURE = "nature", "Nature and views"
    FOOD = "food", "Food"
    SHOPPING = "shopping", "Shopping"
    MUSEUM = "museum", "Art and museums"
    FAITH = "faith", "Religious places"
```

- The first word is saved in the database.
- The second text is shown to people.
- Fixed choices stop spelling mistakes.

### The Place table

`travel/models.py`

```python
class Place(models.Model):
    name = models.CharField(max_length=80)
    city = models.CharField(max_length=60)
    interest = models.CharField(
        max_length=20, choices=Interest.choices, default=Interest.HISTORY)
    lat = models.FloatField("latitude", help_text="Example: 23.0225")
    lng = models.FloatField("longitude", help_text="Example: 72.5714")
    ticket = models.PositiveIntegerField("ticket price (Rs)", default=0)
    visit_minutes = models.PositiveIntegerField("visit time (minutes)", default=60)
    opens = models.TimeField(default=time(9, 0), help_text="Example: 09:00")
    closes = models.TimeField(default=time(18, 0), help_text="Example: 18:00")
    about = models.TextField(blank=True)
```

- `FloatField` stores numbers with a decimal point.
- `ticket` and `visit_minutes` cannot be negative.
- `default` is used when no value is given.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying travel.0001_initial... OK`
- The shell shows `<QuerySet [<Place: Law Garden, Ahmedabad>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: travel_place` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `travel` is in `INSTALLED_APPS` and the file is saved. |
| `NOT NULL constraint failed: travel_place.lat` | Give both `lat` and `lng` when you create a place. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. Why use TextChoices for interests?

   <details><summary>Answer</summary>Only words from the list can be chosen, so there are no spelling mistakes.</details>

---

Next: [Part 06](../part-06/README.md)
