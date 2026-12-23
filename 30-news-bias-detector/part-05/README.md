# Part 05: Models and migrations

**Project:** AI News Summary and Bias Detector | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create database tables for categories and news articles using Python classes.

After this part you can:

- Write a Django model
- Link two tables with a ForeignKey
- Create and apply migrations

## The idea in simple words

A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.

- **Model:** A Python class that becomes one database table.
- **ForeignKey:** A link to another table. Many articles belong to one category.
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

1. Write both classes in `news/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Category.objects.create(name="Science")`.
5. Type `Category.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `news/migrations/0001_initial.py` | new |
| `news/models.py` | changed |

## Code explained

### The Category table

`news/models.py`

```python
class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"
```

- `unique=True` stops two categories with the same name.
- `verbose_name_plural` stops the admin from writing Categorys.

### The Article table

`news/models.py`

```python
class Article(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    source_name = models.CharField(max_length=80, help_text="Who published the story")
    text = models.TextField(max_length=20000, help_text="Up to 20,000 letters")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
```

- `source_name` keeps who published the story.
- `auto_now_add` saves the time automatically.
- The minus sign sorts newest first.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying news.0001_initial... OK`
- The shell shows `<QuerySet [<Category: Science>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: news_category` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `news` is in `INSTALLED_APPS` and the file is saved. |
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
