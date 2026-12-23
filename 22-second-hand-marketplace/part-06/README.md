# Part 06: Admin panel and sample data

**Project:** Second-Hand Product Marketplace | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

## Goal

Manage your data in Django's admin panel and fill the database with one command.

After this part you can:

- Create an admin user
- Register models in the admin
- Write a custom management command

## The idea in simple words

The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.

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

1. Register both models in `market/admin.py`.
2. Create the folders `market/management/commands/`, each with an empty `__init__.py`.
3. Write `seed_demo.py`.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `market/admin.py` | changed |
| `market/management/__init__.py` | new |
| `market/management/commands/__init__.py` | new |
| `market/management/commands/seed_demo.py` | new |

## Code explained

### Show products in the admin

`market/admin.py`

```python
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["title", "category", "condition", "price", "created_at"]
    list_filter = ["category", "condition"]
    search_fields = ["title", "description"]
```

- `list_display` chooses the columns.
- `list_filter` adds filters on the right.
- `search_fields` adds a search box.

### Add the sample data

`market/management/commands/seed_demo.py`

```python
def handle(self, *args, **options):
    for category_name, rows in PRODUCTS.items():
        category, _ = Category.objects.get_or_create(name=category_name)
        for title, condition, age, original, price, area in rows:
            Product.objects.get_or_create(title=title, defaults={
                "category": category, "condition": condition, "age_years": age,
                "original_price": original, "price": price, "area": area,
                "description": "Sample item for practice. You can check it first.",
            })
```

- The outer loop makes a category, the inner loop its products.
- `get_or_create` avoids duplicate rows.

## Expected output

- The terminal prints `Ready: 5 categories, 20 products`
- Categories and Products are listed in the admin
- Running the command again does not make duplicates

![Part 6 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Unknown command: 'seed_demo'` | Check the folder names and both `__init__.py` files. |
| Password is not visible while typing | This is normal. Type it and press Enter. |
| Models are missing in the admin | Register them in `admin.py` and restart the server. |

## Quick quiz

1. Which command creates an admin user?

   <details><summary>Answer</summary>python manage.py createsuperuser</details>

2. What does get_or_create do?

   <details><summary>Answer</summary>It returns the row if it exists; otherwise it creates it.</details>

3. Why do we use invented sample data?

   <details><summary>Answer</summary>Real names and phone numbers of people must not be in a project.</details>

---

Next: [Part 07](../part-07/README.md)
