# Part 06: Admin panel and sample data

**Project:** Mental Wellness Journal | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

## Goal

Manage your data in Django's admin panel and fill the database with one command.

After this part you can:

- Create an admin user
- Register models in the admin
- Write a command with dates that are always fresh

## The idea in simple words

The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.

- **Admin site:** A ready website from Django for managing your tables.
- **Superuser:** A user who can do everything in the admin.
- **timedelta:** A length of time. Today minus 3 days gives the date three days ago.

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

1. Register both models in `journal/admin.py`.
2. Create the folders `journal/management/commands/`, each with an empty `__init__.py`.
3. Write `seed_demo.py`.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `journal/admin.py` | changed |
| `journal/management/__init__.py` | new |
| `journal/management/commands/__init__.py` | new |
| `journal/management/commands/seed_demo.py` | new |

## Code explained

### Show activities in the admin

`journal/admin.py`

```python
@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ["title", "minutes", "lowest_mood", "highest_mood"]
    search_fields = ["title", "steps"]
```

- `list_display` chooses the columns.
- `search_fields` adds a search box.

### Entries with fresh dates

`journal/management/commands/seed_demo.py`

```python
today = timezone.localdate()
for days_ago, mood, feelings, text in ENTRIES:
    Entry.objects.update_or_create(text=text, defaults={
        "date": today - timedelta(days=days_ago), "mood": mood, "feelings": feelings,
    })
```

- The dates are counted back from today.
- `update_or_create` changes the old row and adds no copy.

## Expected output

- The terminal prints `Ready: 10 activities, 8 sample entries`
- Activities and Entries are listed in the admin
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

2. What does update_or_create do?

   <details><summary>Answer</summary>It changes the row if it exists; otherwise it creates it.</details>

3. Why do we count dates back from today?

   <details><summary>Answer</summary>So the sample data never looks old.</details>

---

Next: [Part 07](../part-07/README.md)
