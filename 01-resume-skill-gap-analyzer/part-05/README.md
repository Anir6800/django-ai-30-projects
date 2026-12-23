# Part 05: Models and migrations

**Project:** AI Resume Skill-Gap Analyzer | **Day 5 of 21** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create database tables for skills and job descriptions using Python classes.

After this part you can:

- Write a Django model
- Choose the right field types
- Create and apply migrations

## The idea in simple words

A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.

- **Model:** A Python class that becomes one database table.
- **Field:** One column, such as short text, long text or a date.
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

1. Write both classes in `analyzer/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Skill.objects.create(name="Python")`.
5. Type `Skill.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `analyzer/migrations/0001_initial.py` | new |
| `analyzer/models.py` | changed |

## Code explained

### The Skill table

`analyzer/models.py`

```python
class Skill(models.Model):
    name = models.CharField(max_length=60, unique=True)
    category = models.CharField(max_length=60, blank=True)
    aliases = models.CharField(
        max_length=200, blank=True,
        help_text="Other names, separated by commas. Example: js, es6",
    )
```

- `unique=True` stops two skills with the same name.
- `blank=True` means the field may be empty.
- `aliases` keeps short names such as js.

### The JobDescription table

`analyzer/models.py`

```python
class JobDescription(models.Model):
    title = models.CharField(max_length=120)
    company = models.CharField(max_length=120, blank=True)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.title} at {self.company}" if self.company else self.title
```

- `TextField` has no small length limit.
- `auto_now_add` saves the time automatically.
- The minus sign sorts newest first.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying analyzer.0001_initial... OK`
- The shell shows `<QuerySet [<Skill: Python>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: analyzer_skill` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `analyzer` is in `INSTALLED_APPS` and the file is saved. |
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
