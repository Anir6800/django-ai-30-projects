# Part 06: Admin panel and sample data

**Project:** Pet Care Assistant | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

## Goal

Manage pets in the admin panel, and add 6 made-up pets with one command.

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

1. Register `Pet` in `pets/admin.py`.
2. Create the folders `pets/management/commands/`, each with an empty `__init__.py`.
3. Write `seed_demo.py`.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `pets/admin.py` | changed |
| `pets/management/__init__.py` | new |
| `pets/management/commands/__init__.py` | new |
| `pets/management/commands/seed_demo.py` | new |

## Code explained

### Show pets in the admin

`pets/admin.py`

```python
@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
    list_display = ["name", "species", "breed", "age", "weight"]
    list_filter = ["species"]
    search_fields = ["name", "breed"]
```

- `list_display` chooses the columns. `age` works too.
- `list_filter` adds filters on the right.
- `search_fields` adds a search box.

### Add the sample pets

`pets/management/commands/seed_demo.py`

```python
today = timezone.localdate()
for name, species, breed, days, weight, notes in PETS:
    Pet.objects.get_or_create(name=name, species=species, defaults={
        "breed": breed, "birth_date": today - timedelta(days=days),
        "weight": weight, "notes": notes,
    })
```

- The loop reads one line of the `PETS` list each time.
- `get_or_create` avoids duplicate rows.
- Birthdays are calculated from today, so the ages look right.

## Expected output

- The terminal prints `Ready: 6 pets of 5 kinds`
- Pets can be filtered by kind in the admin
- Running the command again does not make duplicates

![Part 6 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Unknown command: 'seed_demo'` | Check the folder names and both `__init__.py` files. |
| Password is not visible while typing | This is normal. Type it and press Enter. |
| Pets are missing in the admin | Register the model in `admin.py` and restart the server. |

## Quick quiz

1. Which command creates an admin user?

   <details><summary>Answer</summary>python manage.py createsuperuser</details>

2. What does get_or_create do?

   <details><summary>Answer</summary>It returns the row if it exists; otherwise it creates it.</details>

3. What does `today - timedelta(days=300)` mean?

   <details><summary>Answer</summary>The date 300 days ago.</details>

---

Next: [Part 07](../part-07/README.md)
