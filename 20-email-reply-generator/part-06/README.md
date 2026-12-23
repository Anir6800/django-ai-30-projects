# Part 06: Admin panel and sample data

**Project:** AI Email Reply Generator | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

## Goal

Manage email templates in Django's admin panel and fill the database with one command.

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

1. Register `EmailTemplate` in `mailhelper/admin.py`.
2. Create the folders `mailhelper/management/commands/`. `management` and `commands` each need an empty `__init__.py`.
3. Write `seed_demo.py` with one template for each kind of email.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `mailhelper/admin.py` | changed |
| `mailhelper/management/__init__.py` | new |
| `mailhelper/management/commands/__init__.py` | new |
| `mailhelper/management/commands/seed_demo.py` | new |

## Code explained

### Show templates in the admin

`mailhelper/admin.py`

```python
@admin.register(EmailTemplate)
class EmailTemplateAdmin(admin.ModelAdmin):
    list_display = ["name", "intent", "created_at"]
    list_filter = ["intent"]
    search_fields = ["name", "body"]
```

- `list_display` chooses the columns.
- `list_filter` adds a filter for the kind of email.

### One sample template

`mailhelper/management/commands/seed_demo.py`

```python
("Reply to a complaint", "complaint",
 'Thank you for telling me about "{topic}". I understand the problem.\n\n{points}\n\n'
 "Please write to me again if the problem comes back."),
("Reply to a meeting invitation", "meeting",
```

- `{topic}` and `{points}` are empty places. Our app fills them on Day 13.
- `\n\n` starts a new paragraph.

### Add the sample data

`mailhelper/management/commands/seed_demo.py`

```python
def handle(self, *args, **options):
    for name, intent, body in TEMPLATES:
        values = {"intent": intent, "body": body}
        EmailTemplate.objects.get_or_create(name=name, defaults=values)
    count = EmailTemplate.objects.count()
    self.stdout.write(self.style.SUCCESS(f"Ready: {count} email templates"))
```

- `handle` runs when you call the command.
- `get_or_create` avoids duplicate rows.

## Expected output

- The terminal prints `Ready: 6 email templates`
- The admin lists the templates with name and kind
- Running the command again does not make duplicates

![Part 6 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Unknown command: 'seed_demo'` | Check the folder names and both `__init__.py` files. |
| Password is not visible while typing | This is normal. Type it and press Enter. |
| Templates are missing in the admin | Register the model in `admin.py` and restart the server. |

## Quick quiz

1. Which command creates an admin user?

   <details><summary>Answer</summary>python manage.py createsuperuser</details>

2. What does get_or_create do?

   <details><summary>Answer</summary>It returns the row if it exists; otherwise it creates it.</details>

3. What does list_filter add?

   <details><summary>Answer</summary>A filter box beside the admin list.</details>

---

Next: [Part 07](../part-07/README.md)
