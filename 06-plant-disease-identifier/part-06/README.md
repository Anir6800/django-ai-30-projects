# Part 06: Admin panel and sample data

**Project:** Plant Disease Identifier | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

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

1. Register both models in `plantcare/admin.py`.
2. Create the folders `plantcare/management/commands/`, each with an empty `__init__.py`.
3. Write `seed_demo.py`.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `plantcare/admin.py` | changed |
| `plantcare/management/__init__.py` | new |
| `plantcare/management/commands/__init__.py` | new |
| `plantcare/management/commands/seed_demo.py` | new |

## Code explained

### Show diseases in the admin

`plantcare/admin.py`

```python
@admin.register(Disease)
class DiseaseAdmin(admin.ModelAdmin):
    list_display = ["name", "crop", "main_sign"]
    list_filter = ["main_sign", "crop"]
    search_fields = ["name", "signs"]
```

- `list_display` chooses the columns.
- `list_filter` adds filters on the right.
- `search_fields` adds a search box.

### Add the sample data

`plantcare/management/commands/seed_demo.py`

```python
def handle(self, *args, **options):
    for name, local_name in CROPS.items():
        Crop.objects.get_or_create(name=name, defaults={"local_name": local_name})
    for crop, name, main_sign, signs, care in DISEASES:
        Disease.objects.get_or_create(
            crop=Crop.objects.get(name=crop), name=name,
            defaults={"main_sign": main_sign, "signs": signs, "care": care},
        )
```

- `handle` runs when you call the command.
- `get_or_create` avoids duplicate rows.
- Crops come first, because each disease needs a crop.

## Expected output

- The terminal prints `Ready: 7 crops, 15 diseases`
- Crops and Diseases are listed in the admin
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

3. Why must the crops be added first?

   <details><summary>Answer</summary>Each disease has a ForeignKey to a crop.</details>

---

Next: [Part 07](../part-07/README.md)
