# Part 05: Models and migrations

**Project:** Weather-Based Outfit Recommender | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create a database table for clothes using a Python class.

After this part you can:

- Write a Django model
- Choose the right field types
- Create and apply migrations

## The idea in simple words

Imagine a paper label on every hanger in your cupboard: name, type, colour, how warm. The model is the empty label, and each saved item is one filled label.

- **Model:** A Python class that becomes one database table.
- **Field:** One column, such as short text, a number or yes/no.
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

1. Write the lists `KINDS`, `COLOURS`, `OCCASIONS` and `WARMTH` in `outfits/models.py`.
2. Write the `ClothingItem` class.
3. Run `python manage.py makemigrations`, then `python manage.py migrate`.
4. Open `python manage.py shell` and type `ClothingItem.objects.create(name="Blue Raincoat", rain_safe=True)`.
5. Type `ClothingItem.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `outfits/migrations/0001_initial.py` | new |
| `outfits/models.py` | changed |

## Code explained

### Fixed lists

`outfits/models.py`

```python
OCCASIONS = [
    ("college", "College"), ("office", "Office"), ("party", "Party"),
    ("festival", "Festival"), ("sport", "Sport"), ("home", "Home"),
]
```

- The first word is saved, the second is shown to people.
- With fixed words the program can compare your clothes with your plan.

### The clothes table

`outfits/models.py`

```python
class ClothingItem(models.Model):
    name = models.CharField(max_length=80)
    kind = models.CharField("Type", max_length=10, choices=KINDS, default="top")
    colour = models.CharField(max_length=10, choices=COLOURS, default="blue")
    warmth = models.PositiveSmallIntegerField(choices=WARMTH, default=1)
    rain_safe = models.BooleanField(default=False, help_text="Rain does not harm it")
    occasions = models.CharField(
        max_length=80, blank=True, help_text="Separated by commas: college, home",
    )
```

- `warmth` is a number, so we can add it up later.
- `BooleanField` stores only yes or no.

### Text becomes a list

`outfits/models.py`

```python
def occasion_list(self):
    return [name.strip() for name in self.occasions.split(",") if name.strip()]
```

- `college, home` becomes a list with two words.
- Every part of the app uses this one function.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying outfits.0001_initial... OK`
- The shell shows `<QuerySet [<ClothingItem: Blue Raincoat>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: outfits_clothingitem` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `outfits` is in `INSTALLED_APPS` and the file is saved. |
| The shell shows `ClothingItem object (1)` | Write the `__str__` method and restart the shell. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. Why is warmth a number and not a word?

   <details><summary>Answer</summary>So the program can add and compare it.</details>

---

Next: [Part 06](../part-06/README.md)
