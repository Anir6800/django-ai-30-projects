# Part 05: Models and migrations

**Project:** Digital Recipe Notebook | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create one table for recipes and one table for their ingredients, and connect them.

After this part you can:

- Write a Django model
- Connect two tables with a ForeignKey
- Create and apply migrations

## The idea in simple words

A recipe page in a notebook has one title but many ingredient lines. We do the same: one row in the Recipe table and many rows in the Ingredient table that point to it.

- **Model:** A Python class that becomes one database table.
- **ForeignKey:** A link to a row in another table. Many ingredients point to one recipe.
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

1. Write the `MEALS` and `UNITS` lists in `notebook/models.py`.
2. Write the `Recipe` and `Ingredient` classes.
3. Run `python manage.py makemigrations`, then `python manage.py migrate`.
4. Open `python manage.py shell` and type `Recipe.objects.create(title="Dal Rice")`.
5. Type `Recipe.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `notebook/migrations/0001_initial.py` | new |
| `notebook/models.py` | changed |

## Code explained

### The Recipe table

`notebook/models.py`

```python
class Recipe(models.Model):
    title = models.CharField(max_length=120)
    meal = models.CharField(max_length=10, choices=MEALS, default="lunch")
    servings = models.PositiveSmallIntegerField(
        default=2, help_text="For how many people?"
    )
    minutes = models.PositiveSmallIntegerField(default=30)
    steps = models.TextField(help_text="One step per line")
```

- `choices` allows only the four meals in our list.
- `servings` is important later, when we change the number of people.

### The Ingredient table

`notebook/models.py`

```python
class Ingredient(models.Model):
    recipe = models.ForeignKey(
        Recipe, on_delete=models.CASCADE, related_name="ingredients"
    )
    name = models.CharField(max_length=60)
    amount = models.DecimalField(
        max_digits=7, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    unit = models.CharField(max_length=10, choices=UNITS, default="g")
```

- `CASCADE` removes the ingredients when the recipe is deleted.
- `DecimalField` keeps 0.5 exactly. A normal float can be slightly wrong.
- The amount must be more than zero.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying notebook.0001_initial... OK`
- The shell shows `<QuerySet [<Recipe: Dal Rice>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: notebook_recipe` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `notebook` is in `INSTALLED_APPS` and the file is saved. |
| `NOT NULL constraint failed` | An ingredient needs a recipe. Create the recipe first. |

## Quick quiz

1. Why do we use two tables and not one?

   <details><summary>Answer</summary>One recipe can have any number of ingredients.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. What does CASCADE do here?

   <details><summary>Answer</summary>It deletes the ingredients when their recipe is deleted.</details>

---

Next: [Part 06](../part-06/README.md)
