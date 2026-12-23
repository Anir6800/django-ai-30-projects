# Part 06: Admin panel and sample data

**Project:** Digital Recipe Notebook | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

## Goal

Manage recipes with their ingredients in the admin panel and fill the database with one command.

After this part you can:

- Create an admin user
- Edit linked rows on one page
- Write a custom management command

## The idea in simple words

The admin panel is the kitchen drawer where the family keeps the master recipe book. Guests see only the food, but the family can open the drawer and correct a page.

- **Admin site:** A ready website from Django for managing your tables.
- **Inline:** Shows the ingredient rows inside the recipe page.
- **Management command:** Your own `python manage.py something` command.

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
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/admin/ in your browser.

## Build it yourself, step by step

1. Register `Recipe` with an ingredient inline in `notebook/admin.py`.
2. Create the folders `notebook/management/commands/`, each with an empty `__init__.py`.
3. Write `seed_demo.py`.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `notebook/admin.py` | changed |
| `notebook/management/__init__.py` | new |
| `notebook/management/commands/__init__.py` | new |
| `notebook/management/commands/seed_demo.py` | new |

## Code explained

### Recipe and ingredients together

`notebook/admin.py`

```python
class IngredientInline(admin.TabularInline):
    model = Ingredient
    extra = 1


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ["title", "meal", "servings", "minutes"]
    list_filter = ["meal"]
    search_fields = ["title", "ingredients__name"]
    inlines = [IngredientInline]
```

- `TabularInline` shows ingredients as a small table.
- `ingredients__name` searches in the linked table.

### Text becomes rows

`notebook/management/commands/seed_demo.py`

```python
if created:
    for item in ingredients.split("; "):
        amount, unit, name = item.split(" ", 2)
        Ingredient.objects.create(recipe=recipe, name=name, amount=amount, unit=unit)
```

- `1.5 cup rice` is cut into amount, unit and name.
- The 2 in `split` allows names with two words, such as green chilli.
- Old recipes are not filled a second time.

## Expected output

- The terminal prints `Ready: 10 recipes, 66 ingredient rows`
- Every recipe page in the admin shows its ingredients
- Running the command again does not make duplicates

![Part 6 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Unknown command: 'seed_demo'` | Check the folder names and both `__init__.py` files. |
| Password is not visible while typing | This is normal. Type it and press Enter. |
| `not enough values to unpack` | Write every ingredient as amount, unit, name: `1 piece onion`. |

## Quick quiz

1. Which command creates an admin user?

   <details><summary>Answer</summary>python manage.py createsuperuser</details>

2. What does get_or_create give back?

   <details><summary>Answer</summary>The row, and True or False for whether it is new.</details>

3. What is an inline?

   <details><summary>Answer</summary>Linked rows shown inside the page of the main row.</details>

---

Next: [Part 07](../part-07/README.md)
