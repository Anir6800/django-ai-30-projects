# Part 05: Models and migrations

**Project:** AI Food Recipe Finder | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create database tables for ingredients and recipes using Python classes.

After this part you can:

- Write a Django model
- Choose the right field types
- Create and apply migrations

## The idea in simple words

A model is like the labels on kitchen boxes. The labels decide what goes where: name, diet, allergy. Each saved ingredient is one new box on the shelf.

- **Model:** A Python class that becomes one database table.
- **Field:** One column, such as short text, long text or a number.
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

1. Write the `DIETS` list and both classes in `recipes/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Ingredient.objects.create(name="rice")`.
5. Type `Ingredient.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `recipes/migrations/0001_initial.py` | new |
| `recipes/models.py` | changed |

## Code explained

### The Ingredient table

`recipes/models.py`

```python
class Ingredient(models.Model):
    name = models.CharField(max_length=60, unique=True)
    aliases = models.CharField(
        max_length=200, blank=True,
        help_text="Other names, separated by commas. Example: curd, dahi",
    )
    category = models.CharField(max_length=30, blank=True)
    diet = models.CharField(max_length=10, choices=DIETS, default="vegan")
    allergens = models.CharField(
        max_length=100, blank=True, help_text="Example: gluten, soy",
    )
```

- `unique=True` stops two rows with the same name.
- `aliases` keeps other names, so dahi and yogurt are the same food.
- `allergens` is used later to hide unsafe recipes.

### The Recipe table

`recipes/models.py`

```python
class Recipe(models.Model):
    title = models.CharField(max_length=120)
    diet = models.CharField(max_length=10, choices=DIETS, default="veg")
    minutes = models.PositiveSmallIntegerField(default=30)
    servings = models.PositiveSmallIntegerField(default=2)
    ingredients = models.TextField(help_text="One per line. Example: rice - 1 cup")
    steps = models.TextField(help_text="One step per line")
    created_at = models.DateTimeField(auto_now_add=True)
```

- `choices` allows only the four diets in our list.
- `TextField` keeps many lines: one ingredient on each line.
- `auto_now_add` saves the time automatically.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying recipes.0001_initial... OK`
- The shell shows `<QuerySet [<Ingredient: rice>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: recipes_recipe` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `recipes` is in `INSTALLED_APPS` and the file is saved. |
| `UNIQUE constraint failed` | An ingredient with that name already exists. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. What does choices do in a field?

   <details><summary>Answer</summary>It allows only values from a fixed list.</details>

---

Next: [Part 06](../part-06/README.md)
