# Part 06: Admin panel and sample data

**Project:** Weather-Based Outfit Recommender | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

## Goal

Manage clothes in Django's admin panel and fill the wardrobe with one command.

After this part you can:

- Create an admin user
- Register a model in the admin
- Write a custom management command

## The idea in simple words

The admin panel is the store room of a clothes shop. Customers see only the shop. The staff add, change and remove clothes in the store room.

- **Admin site:** A ready website from Django for managing your tables.
- **Management command:** Your own `python manage.py something` command.
- **Seed data:** Sample rows, so the app is not empty on the first day.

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

1. Register `ClothingItem` in `outfits/admin.py`.
2. Create the folders `outfits/management/commands/`, each with an empty `__init__.py`.
3. Write `seed_demo.py` with one line for each item.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `outfits/admin.py` | changed |
| `outfits/management/__init__.py` | new |
| `outfits/management/commands/__init__.py` | new |
| `outfits/management/commands/seed_demo.py` | new |

## Code explained

### Show clothes in the admin

`outfits/admin.py`

```python
@admin.register(ClothingItem)
class ClothingItemAdmin(admin.ModelAdmin):
    list_display = ["name", "kind", "colour", "warmth", "rain_safe"]
    list_filter = ["kind", "rain_safe"]
    search_fields = ["name"]
```

- `list_display` chooses the columns.
- `list_filter` adds filters on the right.
- `search_fields` adds a search box.

### Add the sample data

`outfits/management/commands/seed_demo.py`

```python
def handle(self, *args, **options):
    for line in ITEMS.strip().splitlines():
        name, kind, colour, warmth, rain, occasions = [x.strip() for x in line.split("|")]
        ClothingItem.objects.get_or_create(name=name, defaults={
            "kind": kind, "colour": colour, "warmth": warmth,
            "rain_safe": rain == "yes", "occasions": occasions,
        })
```

- One text line becomes one item.
- `get_or_create` avoids duplicate rows.
- The word yes becomes True.

## Expected output

- The terminal prints `Ready: 25 items, 6 types`
- Clothes are listed in the admin
- Running the command again does not make duplicates

![Part 6 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Unknown command: 'seed_demo'` | Check the folder names and both `__init__.py` files. |
| Password is not visible while typing | This is normal. Type it and press Enter. |
| `not enough values to unpack` | Each line needs five `|` signs. |

## Quick quiz

1. Which command creates an admin user?

   <details><summary>Answer</summary>python manage.py createsuperuser</details>

2. What does get_or_create do?

   <details><summary>Answer</summary>It returns the row if it exists; otherwise it creates it.</details>

3. Why do we add sample clothes?

   <details><summary>Answer</summary>So we can test the app before users add their own.</details>

---

Next: [Part 07](../part-07/README.md)
