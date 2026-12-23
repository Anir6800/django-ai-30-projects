# Part 05: Models and migrations

**Project:** Local Service Finder | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create database tables for areas and service providers using Python classes.

After this part you can:

- Write Django models
- Connect two tables with a ForeignKey
- Create and apply migrations

## The idea in simple words

A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved provider is one new row.

- **Model:** A Python class that becomes one database table.
- **ForeignKey:** A link to another table. Many providers can work in one area.
- **TextChoices:** A fixed list of allowed values, such as Tutor and Plumber.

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

1. Write the three classes in `services_app/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Area.objects.create(name="Navrangpura", city="Ahmedabad", lat=23.0365, lng=72.5611)`.
5. Type `Area.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `services_app/migrations/0001_initial.py` | new |
| `services_app/models.py` | changed |

## Code explained

### A fixed list of services

`services_app/models.py`

```python
class Category(models.TextChoices):
    TUTOR = "tutor", "Tutor"
    ELECTRICIAN = "electrician", "Electrician"
    PLUMBER = "plumber", "Plumber"
    DESIGNER = "designer", "Designer"
    MOBILE = "mobile", "Mobile repair"
    COMPUTER = "computer", "Computer repair"
```

- The first word is saved in the database.
- The second text is shown to people.

### The Area table

`services_app/models.py`

```python
class Area(models.Model):
    """A part of a city. We save only its centre, never a home address."""
    name = models.CharField(max_length=60)
    city = models.CharField(max_length=60)
    lat = models.FloatField("latitude")
    lng = models.FloatField("longitude")
```

- Each area has one centre point.
- All distances will use this point, not a home address.

### The Provider table

`services_app/models.py`

```python
class Provider(models.Model):
    name = models.CharField("name or shop name", max_length=80)
    category = models.CharField(max_length=20, choices=Category.choices)
    area = models.ForeignKey(Area, on_delete=models.PROTECT, related_name="providers")
    rate = models.PositiveIntegerField("price per hour (Rs)")
    experience = models.PositiveSmallIntegerField("years of experience", default=1)
    about = models.TextField(help_text="What work do you do?")
    phone = models.CharField(max_length=10, help_text="Hidden until you accept a booking")
```

- `PROTECT` stops us from deleting an area that has providers.
- `PositiveIntegerField` does not allow a negative price.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying services_app.0001_initial... OK`
- The shell shows `<QuerySet [<Area: Navrangpura, Ahmedabad>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: services_app_area` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `services_app` is in `INSTALLED_APPS` and the file is saved. |
| `Cannot assign "Navrangpura"` | `area` needs an Area object, not a text. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. Why do we save the area and not the address?

   <details><summary>Answer</summary>An address is private. The area is enough to show the distance.</details>

---

Next: [Part 06](../part-06/README.md)
