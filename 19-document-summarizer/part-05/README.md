# Part 05: Models and migrations

**Project:** Smart Document Summarizer | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create database tables for categories and documents using Python classes.

After this part you can:

- Write a Django model
- Link two tables with a ForeignKey
- Create and apply migrations

## The idea in simple words

A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.

- **Model:** A Python class that becomes one database table.
- **ForeignKey:** A link to another table. Many documents belong to one category.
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

1. Write both classes in `docs/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Category.objects.create(name="Reports")`.
5. Type `Category.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `docs/migrations/0001_initial.py` | new |
| `docs/models.py` | changed |

## Code explained

### The Category table

`docs/models.py`

```python
class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"
```

- `unique=True` stops two categories with the same name.
- `verbose_name_plural` stops the admin from writing Categorys.

### The Document table

`docs/models.py`

```python
class Document(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    title = models.CharField(max_length=120)
    text = models.TextField(help_text="All the words of the document")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
```

- `TextField` has no small length limit.
- `auto_now_add` saves the time automatically.
- The minus sign sorts newest first.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying docs.0001_initial... OK`
- The shell shows `<QuerySet [<Category: Reports>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: docs_category` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `docs` is in `INSTALLED_APPS` and the file is saved. |
| `UNIQUE constraint failed` | A category with that name already exists. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. What does a ForeignKey do?

   <details><summary>Answer</summary>It links a row to one row of another table.</details>

---

Next: [Part 06](../part-06/README.md)
