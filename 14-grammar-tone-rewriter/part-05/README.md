# Part 05: Models and migrations

**Project:** AI Grammar and Tone Rewriter | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create a database table that stores the texts a student wants to improve.

After this part you can:

- Write a Django model
- Choose the right field types
- Create and apply migrations

## The idea in simple words

A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved draft is one new row.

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

1. Write the `Draft` class in `writer/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and create one draft with `Draft.objects.create(...)`.
5. Type `Draft.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `writer/migrations/0001_initial.py` | new |
| `writer/models.py` | changed |

## Code explained

### The fields of a draft

`writer/models.py`

```python
class Draft(models.Model):
    title = models.CharField(max_length=120)
    text = models.TextField("your text")
    created_at = models.DateTimeField(auto_now_add=True)
```

- `CharField` is for short text with a limit.
- `TextField` has no small length limit.
- `auto_now_add` saves the time automatically.

### Order and name

`writer/models.py`

```python
class Meta:
    ordering = ["-created_at", "-id"]

def __str__(self):
    return self.title
```

- The minus sign sorts newest first.
- `__str__` gives each draft a readable name.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying writer.0001_initial... OK`
- The shell shows `<Draft: First draft>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: writer_draft` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `writer` is in `INSTALLED_APPS` and the file is saved. |
| `name 'Draft' is not defined` | Run `from writer.models import Draft` in the shell first. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. What is __str__ for?

   <details><summary>Answer</summary>It gives a readable name to the object.</details>

---

Next: [Part 06](../part-06/README.md)
