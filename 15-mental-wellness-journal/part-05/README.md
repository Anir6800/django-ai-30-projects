# Part 05: Models and migrations

**Project:** Mental Wellness Journal | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create database tables for journal entries and for small, safe activities.

After this part you can:

- Write a Django model
- Use choices for the five moods
- Create and apply migrations

## The idea in simple words

A model is like the printed lines in a diary. The lines decide where the date, the mood and the text go. Each saved object is one new page.

- **Model:** A Python class that becomes one database table.
- **Choices:** A fixed list of allowed values. Mood is a number from 1 to 5 with a name.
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

1. Write both classes in `journal/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Activity.objects.create(title="Slow walk")`.
5. Type `Activity.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `journal/migrations/0001_initial.py` | new |
| `journal/models.py` | changed |

## Code explained

### What one entry keeps

`journal/models.py`

```python
date = models.DateField(default=timezone.localdate)
mood = models.PositiveSmallIntegerField(choices=MOODS)
feelings = models.JSONField(default=list, blank=True)
text = models.TextField(max_length=5000)
created_at = models.DateTimeField(auto_now_add=True)
```

- Today's date is filled in automatically.
- `JSONField` keeps a list of feelings.
- The text can have up to 5000 letters.

### The Activity table

`journal/models.py`

```python
title = models.CharField(max_length=80, unique=True)
steps = models.TextField(help_text="How to do it, in simple words")
minutes = models.PositiveSmallIntegerField(default=5)
lowest_mood = models.PositiveSmallIntegerField(default=1)
highest_mood = models.PositiveSmallIntegerField(default=5)
```

- `unique=True` stops two activities with the same title.
- Lowest and highest mood say when an activity fits.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying journal.0001_initial... OK`
- The shell shows `<QuerySet [<Activity: Slow walk>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: journal_activity` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `journal` is in `INSTALLED_APPS` and the file is saved. |
| `UNIQUE constraint failed` | An activity with that title already exists. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Why do we save the mood as a number?

   <details><summary>Answer</summary>Then we can calculate an average later.</details>

3. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

---

Next: [Part 06](../part-06/README.md)
