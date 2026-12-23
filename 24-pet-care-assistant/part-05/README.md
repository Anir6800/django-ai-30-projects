# Part 05: Models and migrations

**Project:** Pet Care Assistant | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create a database table for pets using a Python class, and calculate the age of each pet.

After this part you can:

- Write a Django model
- Calculate a value with a property
- Create and apply migrations

## The idea in simple words

A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved pet is one new row.

- **Model:** A Python class that becomes one database table.
- **Property:** A value that is calculated when we need it and not saved.
- **TextChoices:** A fixed list of allowed values, such as Dog and Cat.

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

1. Write the `Species` and `Pet` classes in `pets/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Pet.objects.create(name="Bruno", species="dog", breed="Labrador", birth_date="2024-03-15", weight=24.5)`.
5. Type `Pet.objects.first().age` to see the age.

## Files in this part

| File | Status |
|---|---|
| `pets/migrations/0001_initial.py` | new |
| `pets/models.py` | changed |

## Code explained

### A fixed list of pets

`pets/models.py`

```python
class Species(models.TextChoices):
    DOG = "dog", "Dog"
    CAT = "cat", "Cat"
    BIRD = "bird", "Bird"
    RABBIT = "rabbit", "Rabbit"
    FISH = "fish", "Fish"
```

- The first word is saved in the database.
- The second text is shown to people.

### The Pet table

`pets/models.py`

```python
class Pet(models.Model):
    name = models.CharField(max_length=40)
    species = models.CharField("kind of pet", max_length=10, choices=Species.choices)
    breed = models.CharField(max_length=60, blank=True, help_text="This is optional")
    birth_date = models.DateField(help_text="A guess is fine")
    weight = models.DecimalField("weight (kg)", max_digits=5, decimal_places=2)
    notes = models.TextField(blank=True, help_text="Food, habits, things to remember")
```

- `blank=True` means the form may leave it empty.
- `DecimalField` keeps numbers like 4.20 exact.

### Calculate the age

`pets/models.py`

```python
def age(self):
    """For example: 5 months, 1 year, 7 years."""
    today = timezone.localdate()
    born = self.birth_date
    months = (today.year - born.year) * 12 + today.month - born.month
    if today.day < born.day:
        months -= 1  # this month is not complete yet
    number, word = (months // 12, "year") if months >= 12 else (months, "month")
    return f"{number} {word}" if number == 1 else f"{number} {word}s"
```

- First we count the complete months.
- 12 months or more are shown as years.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying pets.0001_initial... OK`
- The shell shows `<QuerySet [<Pet: Bruno>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: pets_pet` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `pets` is in `INSTALLED_APPS` and the file is saved. |
| `'str' object has no attribute 'year'` | Read the pet from the database first. Then the date is a real date, not text. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. Why do we save the birthday and not the age?

   <details><summary>Answer</summary>The age changes every month. The birthday never changes.</details>

---

Next: [Part 06](../part-06/README.md)
