# Part 06: Admin panel and sample data

**Project:** AI Travel Day Planner | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

## Goal

Manage the places in Django's admin panel and add 24 sample places with one command.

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

1. Register `Place` in `travel/admin.py`.
2. Create the folders `travel/management/commands/`, each with an empty `__init__.py`.
3. Write `seed_demo.py`.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `travel/admin.py` | changed |
| `travel/management/__init__.py` | new |
| `travel/management/commands/__init__.py` | new |
| `travel/management/commands/seed_demo.py` | new |

## Code explained

### Show places in the admin

`travel/admin.py`

```python
@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display = ["name", "city", "interest", "ticket", "visit_minutes"]
    list_filter = ["city", "interest"]
    search_fields = ["name", "city"]
```

- `list_display` chooses the columns.
- `list_filter` adds filters on the right.
- `search_fields` adds a search box.

### Add the sample data

`travel/management/commands/seed_demo.py`

```python
def handle(self, *args, **options):
    for city, rows in PLACES.items():
        for name, interest, lat, lng, ticket, minutes, opens, closes, about in rows:
            Place.objects.get_or_create(name=name, city=city, defaults={
                "interest": interest, "lat": lat, "lng": lng, "ticket": ticket,
                "visit_minutes": minutes, "opens": time(opens), "closes": time(closes),
                "about": about,
            })
```

- `handle` runs when you call the command.
- `get_or_create` avoids duplicate rows.
- `time(9)` means 09:00.

## Expected output

- The terminal prints `Ready: 24 places in 3 cities`
- Places are listed in the admin with filters for city and interest
- Running the command again does not make duplicates

![Part 6 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Unknown command: 'seed_demo'` | Check the folder names and both `__init__.py` files. |
| Password is not visible while typing | This is normal. Type it and press Enter. |
| Places are missing in the admin | Register the model in `admin.py` and restart the server. |

## Quick quiz

1. Which command creates an admin user?

   <details><summary>Answer</summary>python manage.py createsuperuser</details>

2. What does get_or_create do?

   <details><summary>Answer</summary>It returns the row if it exists; otherwise it creates it.</details>

3. What does list_filter do?

   <details><summary>Answer</summary>It adds filter links on the right side of the admin list.</details>

---

Next: [Part 07](../part-07/README.md)
