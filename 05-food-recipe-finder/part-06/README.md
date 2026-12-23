# Part 06: Admin panel and sample data

**Project:** AI Food Recipe Finder | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

## Goal

Manage your data in Django's admin panel and fill the database with one command.

After this part you can:

- Create an admin user
- Register models in the admin
- Write a custom management command

## The idea in simple words

The admin panel is the store room of a restaurant. Guests never see it, but the staff go there to add, change and count the food.

- **Admin site:** A ready website from Django for managing your tables.
- **Superuser:** A user who can do everything in the admin.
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

1. Register both models in `recipes/admin.py`.
2. Create the folders `recipes/management/commands/`, each with an empty `__init__.py`.
3. Copy `seed_data.py` with the sample ingredients and recipes.
4. Write `seed_demo.py` and run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `recipes/admin.py` | changed |
| `recipes/management/__init__.py` | new |
| `recipes/management/commands/__init__.py` | new |
| `recipes/management/commands/seed_data.py` | new |
| `recipes/management/commands/seed_demo.py` | new |

## Code explained

### Show ingredients in the admin

`recipes/admin.py`

```python
@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "diet", "allergens"]
    list_filter = ["category", "diet"]
    search_fields = ["name", "aliases"]
```

- `list_display` chooses the columns.
- `list_filter` adds filters on the right.
- `search_fields` adds a search box.

### Add the sample data

`recipes/management/commands/seed_demo.py`

```python
def handle(self, *args, **options):
    for line in INGREDIENTS.strip().splitlines():
        name, category, diet, allergens, aliases = [x.strip() for x in line.split("|")]
        Ingredient.objects.get_or_create(name=name, defaults={
            "category": category, "diet": diet, "allergens": allergens,
            "aliases": aliases,
        })
```

- `handle` runs when you call the command.
- One text line becomes one ingredient.
- `get_or_create` avoids duplicate rows.

## Expected output

- The terminal prints `Ready: 60 ingredients, 14 recipes`
- Ingredients and Recipes are listed in the admin
- Running the command again does not make duplicates

![Part 6 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Unknown command: 'seed_demo'` | Check the folder names and both `__init__.py` files. |
| Password is not visible while typing | This is normal. Type it and press Enter. |
| `not enough values to unpack` | Each ingredient line needs four `|` signs, even when a part is empty. |

## Quick quiz

1. Which command creates an admin user?

   <details><summary>Answer</summary>python manage.py createsuperuser</details>

2. What does get_or_create do?

   <details><summary>Answer</summary>It returns the row if it exists; otherwise it creates it.</details>

3. What does list_display control?

   <details><summary>Answer</summary>The columns shown in the admin list.</details>

---

Next: [Part 07](../part-07/README.md)
