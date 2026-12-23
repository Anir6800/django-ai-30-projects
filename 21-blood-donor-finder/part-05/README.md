# Part 05: Models and migrations

**Project:** Blood Donor Finder | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create database tables for areas and donors, and think about privacy from the first day.

After this part you can:

- Write Django models
- Connect two tables with a ForeignKey
- Create and apply migrations

## The idea in simple words

A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved donor is one new row.

- **Model:** A Python class that becomes one database table.
- **ForeignKey:** A link to another table. Many donors can live in one area.
- **Data privacy:** Save only what you need. We save the area, never the home address.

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

1. Write the three classes in `donors/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Area.objects.create(name="Navrangpura", city="Ahmedabad", lat=23.0365, lng=72.5611)`.
5. Type `Area.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `donors/migrations/0001_initial.py` | new |
| `donors/models.py` | changed |

## Code explained

### The Area table

`donors/models.py`

```python
class Area(models.Model):
    """A part of a city. We save only its centre, never a home address."""
    name = models.CharField(max_length=60)
    city = models.CharField(max_length=60)
    lat = models.FloatField("latitude")
    lng = models.FloatField("longitude")
```

- Each area has one centre point.
- All distances will use this point.

### The Donor table

`donors/models.py`

```python
name = models.CharField(max_length=80)
blood_group = models.CharField(max_length=3, choices=BloodGroup.choices)
area = models.ForeignKey(Area, on_delete=models.PROTECT, related_name="donors")
phone = models.CharField(max_length=10, help_text="Hidden until you accept a request")
last_donation = models.DateField(null=True, blank=True, help_text="Leave empty if never")
gap_days = models.PositiveSmallIntegerField(
    "minimum gap between donations", choices=GAPS, default=90)
available = models.BooleanField("I can donate now", default=True)
```

- `PROTECT` stops us from deleting an area that has donors.
- `null=True` means the date may be empty.

### Hide the full name

`donors/models.py`

```python
def short_name(self):
    """Asha Patel becomes Asha P., so the full name stays private."""
    first, *rest = self.name.split()
    return f"{first} {rest[-1][0]}." if rest else first
```

- `*rest` collects all words after the first.
- Other users see only `Asha P.`

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying donors.0001_initial... OK`
- The shell shows `<QuerySet [<Area: Navrangpura, Ahmedabad>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: donors_area` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `donors` is in `INSTALLED_APPS` and the file is saved. |
| `Cannot assign "Navrangpura"` | `area` needs an Area object, not a text. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. Why do we save the area and not the address?

   <details><summary>Answer</summary>The app needs only an approximate distance, and an address is private.</details>

---

Next: [Part 06](../part-06/README.md)
