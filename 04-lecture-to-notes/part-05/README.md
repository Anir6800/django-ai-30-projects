# Part 05: Models and migrations

**Project:** Voice Lecture-to-Notes Converter | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create database tables for subjects and lectures using Python classes.

After this part you can:

- Write a Django model
- Link two tables with a ForeignKey
- Create and apply migrations

## The idea in simple words

A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.

- **Model:** A Python class that becomes one database table.
- **ForeignKey:** A link to another table. Many lectures belong to one subject.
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

1. Write both classes in `lectures/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Subject.objects.create(name="Physics")`.
5. Type `Subject.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `lectures/migrations/0001_initial.py` | new |
| `lectures/models.py` | changed |

## Code explained

### The Subject table

`lectures/models.py`

```python
class Subject(models.Model):
    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ["name"]
```

- `unique=True` stops two subjects with the same name.
- `ordering` sorts the subjects by name.

### The Lecture table

`lectures/models.py`

```python
class Lecture(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    title = models.CharField(max_length=120)
    transcript = models.TextField(help_text="The words of the lecture as text")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
```

- `TextField` has no small length limit.
- `auto_now_add` saves the time automatically.
- The minus sign sorts newest first.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying lectures.0001_initial... OK`
- The shell shows `<QuerySet [<Subject: Physics>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: lectures_subject` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `lectures` is in `INSTALLED_APPS` and the file is saved. |
| `UNIQUE constraint failed` | A subject with that name already exists. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. What does a ForeignKey do?

   <details><summary>Answer</summary>It links a row to one row of another table.</details>

---

Next: [Part 06](../part-06/README.md)
