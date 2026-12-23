# Part 06: Admin panel and sample data

**Project:** AI Language Pronunciation Assistant | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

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

1. Register both models in `speaking/admin.py`.
2. Create the folders `speaking/management/commands/`. Put an empty `__init__.py` in `management` and in `commands`.
3. Write `seed_demo.py` and save it as UTF-8.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `speaking/admin.py` | changed |
| `speaking/management/__init__.py` | new |
| `speaking/management/commands/__init__.py` | new |
| `speaking/management/commands/seed_demo.py` | new |

## Code explained

### Show phrases in the admin

`speaking/admin.py`

```python
@admin.register(Phrase)
class PhraseAdmin(admin.ModelAdmin):
    list_display = ["text", "language", "level", "created_at"]
    list_filter = ["language", "level"]
    search_fields = ["text", "meaning"]
```

- `list_display` chooses the columns.
- `list_filter` adds a filter on the right.
- `search_fields` adds a search box.

### Add the sample data

`speaking/management/commands/seed_demo.py`

```python
def handle(self, *args, **options):
    for (name, code), items in PHRASES.items():
        language, _ = Language.objects.get_or_create(name=name, defaults={"code": code})
        for level, text, meaning in items:
            Phrase.objects.get_or_create(
                text=text, defaults={
                    "language": language, "level": level, "meaning": meaning}
            )
```

- `handle` runs when you call the command.
- `get_or_create` avoids duplicate rows.
- Django saves Hindi and accents without extra work.

## Expected output

- The terminal prints `Ready: 4 languages, 24 phrases`
- Languages and Phrases are listed in the admin
- Running the command again does not make duplicates

![Part 6 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Unknown command: 'seed_demo'` | Check the folder names and both `__init__.py` files. |
| Hindi text shows as `???` | Save the file with UTF-8 encoding in VS Code. |
| Models are missing in the admin | Register them in `admin.py` and restart the server. |

## Quick quiz

1. Which command creates an admin user?

   <details><summary>Answer</summary>python manage.py createsuperuser</details>

2. What does get_or_create do?

   <details><summary>Answer</summary>It returns the row if it exists; otherwise it creates it.</details>

3. What does list_display control?

   <details><summary>Answer</summary>The columns shown in the admin list.</details>

---

Next: [Part 07](../part-07/README.md)
