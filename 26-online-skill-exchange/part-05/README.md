# Part 05: Models and migrations

**Project:** Online Skill Exchange | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create a database table for the skills that students can teach and learn.

After this part you can:

- Write a Django model
- Choose the right field types
- Create and apply migrations

## The idea in simple words

A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.

- **Model:** A Python class that becomes one database table.
- **Choices:** A fixed list of allowed values, such as our five categories.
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

1. Write the class in `exchange/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Skill.objects.create(name="Guitar")`.
5. Type `Skill.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `exchange/migrations/0001_initial.py` | new |
| `exchange/models.py` | changed |

## Code explained

### The columns

`exchange/models.py`

```python
name = models.CharField(max_length=60, unique=True)
category = models.CharField(max_length=20, choices=CATEGORIES)
description = models.TextField(help_text="What will the learner be able to do?")
first_session = models.CharField(
    max_length=200, blank=True,
    help_text="A simple plan for the first hour. Example: learn three chords",
)
created_at = models.DateTimeField(auto_now_add=True)
```

- `unique=True` stops two skills with the same name.
- `TextField` has no small length limit.
- `blank=True` means the field may be empty.

### Order and name

`exchange/models.py`

```python
class Meta:
    ordering = ["name"]

def __str__(self):
    return self.name
```

- `ordering` sorts the skills from A to Z.
- `__str__` gives the object a readable name.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying exchange.0001_initial... OK`
- The shell shows `<QuerySet [<Skill: Guitar>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: exchange_skill` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `exchange` is in `INSTALLED_APPS` and the file is saved. |
| `UNIQUE constraint failed` | A skill with that name already exists. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. What is __str__ for?

   <details><summary>Answer</summary>It gives a readable name to the object.</details>

---

Next: [Part 06](../part-06/README.md)
