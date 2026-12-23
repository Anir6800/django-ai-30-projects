# Part 05: Models and migrations

**Project:** AI Fitness Workout Generator | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create a database table for exercises, with the information we need to choose safe ones.

After this part you can:

- Write a Django model
- Choose the right field types
- Create and apply migrations

## The idea in simple words

A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.

- **Model:** A Python class that becomes one database table.
- **JSONField:** One field that stores a list, such as knee and back.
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

1. Write the class in `fitness/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Exercise.objects.create(name="Wall Push-up")`.
5. Type `Exercise.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `fitness/migrations/0001_initial.py` | new |
| `fitness/models.py` | changed |

## Code explained

### The columns

`fitness/models.py`

```python
name = models.CharField(max_length=60)
muscle = models.CharField(max_length=20, choices=MUSCLES)
level = models.PositiveSmallIntegerField(choices=LEVELS, default=1)
equipment = models.CharField(max_length=20, choices=EQUIPMENT, default="none")
minutes = models.PositiveSmallIntegerField(default=4, help_text="Time with short breaks")
low_impact = models.BooleanField("Low impact, no jumping", default=True)
avoid_for = models.JSONField("Not good for a sore", default=list, blank=True)
how_to = models.TextField("How to do it")
```

- `choices` allows only values from our lists.
- `avoid_for` lists sore areas that do not fit this exercise.
- `low_impact` means no jumping.

### Order and names

`fitness/models.py`

```python
class Meta:
    ordering = ["name", "id"]

def __str__(self):
    return self.name

def limit_names(self):
    return [label for key, label in self.LIMITS if key in self.avoid_for]
```

- `ordering` sorts the exercises from A to Z.
- `limit_names` gives readable names for the page.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying fitness.0001_initial... OK`
- The shell shows `<QuerySet [<Exercise: Wall Push-up>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: fitness_exercise` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `fitness` is in `INSTALLED_APPS` and the file is saved. |
| All rows share one list | Write `default=list` without brackets, not `default=[]`. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. What is avoid_for used for?

   <details><summary>Answer</summary>To leave out exercises that do not fit a sore knee, back, shoulder or wrist.</details>

---

Next: [Part 06](../part-06/README.md)
