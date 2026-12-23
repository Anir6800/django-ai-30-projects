# Part 05: Models and migrations

**Project:** Second-Hand Product Marketplace | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create database tables for categories and products using Python classes.

After this part you can:

- Write a Django model
- Link two tables with a ForeignKey
- Create and apply migrations

## The idea in simple words

Think of a second-hand shop. Each shelf has a name, such as Books, and each item on it has a small price tag. The shelf is the Category table and the tag is the Product table.

- **Model:** A Python class that becomes one database table.
- **ForeignKey:** A link between tables. One category can have many products.
- **Validator:** A small rule for one field, such as: the price must be at least 1.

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

1. Write both classes in `market/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Category.objects.create(name="Books")`.
5. Type `Category.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `market/migrations/0001_initial.py` | new |
| `market/models.py` | changed |

## Code explained

### The Category table

`market/models.py`

```python
class Category(models.Model):
    name = models.CharField(max_length=40, unique=True, help_text="Example: Books")
```

- `unique=True` stops two categories with the same name.

### The Product table

`market/models.py`

```python
class Product(models.Model):
    title = models.CharField(max_length=80, help_text="Example: Gear bicycle, 26 inch")
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="products"
    )
    condition = models.CharField(max_length=5, choices=CONDITIONS)
    age_years = models.PositiveSmallIntegerField(
        "Age in years", validators=[MaxValueValidator(30)],
        help_text="0 means less than one year",
```

- `category` links each product to one category.
- `condition` uses a fixed list of three values.
- The age and the price when new help us find a fair price on Day 13.

### Think about privacy early

`market/models.py`

```python
contact = models.CharField(
    max_length=80, blank=True,
    help_text="Phone or email. Only a buyer whose offer is accepted can see it.",
)
```

- No page shows the contact yet.
- On Day 15 only the right buyer will see it.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying market.0001_initial... OK`
- The shell shows `<QuerySet [<Category: Books>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: market_category` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `market` is in `INSTALLED_APPS` and the file is saved. |
| `UNIQUE constraint failed` | A category with that name already exists. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. What does a ForeignKey do?

   <details><summary>Answer</summary>It links a row to a row in another table.</details>

3. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

---

Next: [Part 06](../part-06/README.md)
