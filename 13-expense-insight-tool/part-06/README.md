# Part 06: Admin panel and sample data

**Project:** Personal Expense Insight Tool | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

## Goal

Manage expenses in Django's admin panel and fill the database with one command.

After this part you can:

- Create an admin user
- Register a model in the admin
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

1. Register `Expense` in `expenses/admin.py`.
2. Create the folders `expenses/management/commands/`. `management` and `commands` each need an empty `__init__.py`.
3. Write `seed_demo.py` with 8 invented expenses.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `expenses/admin.py` | changed |
| `expenses/management/__init__.py` | new |
| `expenses/management/commands/__init__.py` | new |
| `expenses/management/commands/seed_demo.py` | new |

## Code explained

### Show expenses in the admin

`expenses/admin.py`

```python
@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ["note", "category", "amount", "date"]
    list_filter = ["category"]
    search_fields = ["note"]
```

- `list_display` chooses the columns.
- `list_filter` adds a filter for the category.

### Add the sample data

`expenses/management/commands/seed_demo.py`

```python
def handle(self, *args, **options):
    for date, category, note, amount in EXPENSES:
        values = {"category": category, "amount": amount}
        Expense.objects.get_or_create(note=note, date=date, defaults=values)
    self.stdout.write(self.style.SUCCESS(f"Ready: {Expense.objects.count()} expenses"))
```

- `handle` runs when you call the command.
- `get_or_create` avoids duplicate rows.
- `defaults` is used only when a new row is made.

## Expected output

- The terminal prints `Ready: 8 expenses`
- The admin lists the expenses with category and amount
- Running the command again does not make duplicates

![Part 6 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Unknown command: 'seed_demo'` | Check the folder names and both `__init__.py` files. |
| Password is not visible while typing | This is normal. Type it and press Enter. |
| Expenses are missing in the admin | Register the model in `admin.py` and restart the server. |

## Quick quiz

1. Which command creates an admin user?

   <details><summary>Answer</summary>python manage.py createsuperuser</details>

2. What does get_or_create do?

   <details><summary>Answer</summary>It returns the row if it exists; otherwise it creates it.</details>

3. What does list_filter add?

   <details><summary>Answer</summary>A filter box beside the admin list.</details>

---

Next: [Part 07](../part-07/README.md)
