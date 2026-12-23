# Part 06: Admin panel and sample data

**Project:** AI Fitness Workout Generator | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

## Goal

Manage your data in Django's admin panel and fill the database with one command.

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

1. Register the model in `fitness/admin.py`.
2. Create the folders `fitness/management/commands/`, each with an empty `__init__.py`.
3. Write `seed_demo.py`.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `fitness/admin.py` | changed |
| `fitness/management/__init__.py` | new |
| `fitness/management/commands/__init__.py` | new |
| `fitness/management/commands/seed_demo.py` | new |

## Code explained

### Show exercises in the admin

`fitness/admin.py`

```python
@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ["name", "muscle", "level", "equipment", "low_impact"]
    list_filter = ["muscle", "level", "equipment", "low_impact"]
    search_fields = ["name", "how_to"]
```

- `list_display` chooses the columns.
- `list_filter` adds filters on the right.
- `search_fields` adds a search box.

### Add the sample data

`fitness/management/commands/seed_demo.py`

```python
def handle(self, *args, **options):
    fields = ["muscle", "level", "equipment", "minutes",
              "low_impact", "avoid_for", "how_to"]
    for name, *values in EXERCISES:
        Exercise.objects.get_or_create(name=name, defaults=dict(zip(fields, values)))
    self.stdout.write(self.style.SUCCESS(f"Ready: {len(EXERCISES)} exercises"))
```

- `*values` takes all values after the name.
- `zip` joins field names and values.
- `get_or_create` avoids duplicate rows.

## Expected output

- The terminal prints `Ready: 32 exercises`
- Exercises are listed in the admin with muscle and level
- Running the command again does not make duplicates

![Part 6 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Unknown command: 'seed_demo'` | Check the folder names and both `__init__.py` files. |
| Password is not visible while typing | This is normal. Type it and press Enter. |
| The model is missing in the admin | Register it in `admin.py` and restart the server. |

## Quick quiz

1. Which command creates an admin user?

   <details><summary>Answer</summary>python manage.py createsuperuser</details>

2. What does get_or_create do?

   <details><summary>Answer</summary>It returns the row if it exists; otherwise it creates it.</details>

3. What does list_filter add?

   <details><summary>Answer</summary>Filters on the right side of the admin list.</details>

---

Next: [Part 07](../part-07/README.md)
