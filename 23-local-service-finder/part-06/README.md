# Part 06: Admin panel and sample data

**Project:** Local Service Finder | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

## Goal

Manage areas and providers in the admin panel, and add 24 made-up providers with one command.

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

1. Register both models in `services_app/admin.py`.
2. Create the folders `services_app/management/commands/`, each with an empty `__init__.py`.
3. Write `seed_demo.py`.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `services_app/admin.py` | changed |
| `services_app/management/__init__.py` | new |
| `services_app/management/commands/__init__.py` | new |
| `services_app/management/commands/seed_demo.py` | new |

## Code explained

### Show providers in the admin

`services_app/admin.py`

```python
@admin.register(Provider)
class ProviderAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "area", "rate", "experience"]
    list_filter = ["category", "area"]
    search_fields = ["name", "about"]
```

- `list_display` chooses the columns.
- `list_filter` adds filters on the right.
- `search_fields` adds a search box.

### Add the sample providers

`services_app/management/commands/seed_demo.py`

```python
for category, rows in PROVIDERS.items():
    for name, area, rate, years, about in rows:
        number += 1
        Provider.objects.get_or_create(name=name, category=category, defaults={
            "area": Area.objects.get(name=area), "rate": rate, "experience": years,
            "about": about, "phone": f"00000{number:05d}",
        })
```

- The outer loop goes over the categories.
- `get_or_create` avoids duplicate rows.
- `{number:05d}` makes 5 digits, so the phone numbers are clearly fake.

## Expected output

- The terminal prints `Ready: 24 providers in 8 areas`
- Providers can be filtered by category in the admin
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

3. Why are the phone numbers fake?

   <details><summary>Answer</summary>So nobody calls a real person by mistake.</details>

---

Next: [Part 07](../part-07/README.md)
