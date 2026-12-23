# Part 06: Admin panel and sample data

**Project:** Blood Donor Finder | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

## Goal

Manage areas and donors in the admin panel, and add 24 made-up donors with one command.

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

1. Register both models in `donors/admin.py`.
2. Create the folders `donors/management/commands/`, each with an empty `__init__.py`.
3. Write `seed_demo.py`.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `donors/admin.py` | changed |
| `donors/management/__init__.py` | new |
| `donors/management/commands/__init__.py` | new |
| `donors/management/commands/seed_demo.py` | new |

## Code explained

### Show donors in the admin

`donors/admin.py`

```python
@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
    list_display = ["short_name", "blood_group", "area", "last_donation", "available"]
    list_filter = ["blood_group", "available", "area"]
    search_fields = ["name"]
```

- `list_display` chooses the columns.
- `list_filter` adds filters on the right.
- The phone number is not a column, because it is private.

### Add the sample donors

`donors/management/commands/seed_demo.py`

```python
today = timezone.localdate()
for number, (name, group, area, days, gap) in enumerate(DONORS, start=1):
    last = today - timedelta(days=days) if days else None
    Donor.objects.get_or_create(name=name, phone=f"00000{number:05d}", defaults={
        "blood_group": group, "area": Area.objects.get(name=area),
        "last_donation": last, "gap_days": gap, "consent": True,
    })
```

- Dates are counted back from today, so they never look old.
- `get_or_create` avoids duplicate rows.
- `{number:05d}` makes 5 digits, such as 00001.

## Expected output

- The terminal prints `Ready: 24 donors in 8 areas`
- Donors can be filtered by blood group in the admin
- Running the command again does not make duplicates

![Part 6 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Unknown command: 'seed_demo'` | Check the folder names and both `__init__.py` files. |
| Password is not visible while typing | This is normal. Type it and press Enter. |
| Real phone numbers in sample data | Never do this. Use clearly fake numbers such as 00000 00001. |

## Quick quiz

1. Which command creates an admin user?

   <details><summary>Answer</summary>python manage.py createsuperuser</details>

2. What does get_or_create do?

   <details><summary>Answer</summary>It returns the row if it exists; otherwise it creates it.</details>

3. Why do we count dates from today?

   <details><summary>Answer</summary>So the sample data is always up to date.</details>

---

Next: [Part 07](../part-07/README.md)
