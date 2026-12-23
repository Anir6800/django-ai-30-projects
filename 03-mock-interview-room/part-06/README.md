# Part 06: Admin panel and sample data

**Project:** AI Mock Interview Room | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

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

1. Register both models in `interview/admin.py`.
2. Create the folders `interview/management/commands/`. Put an empty `__init__.py` in `management` and in `commands`.
3. Write `seed_demo.py`.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `interview/admin.py` | changed |
| `interview/management/__init__.py` | new |
| `interview/management/commands/__init__.py` | new |
| `interview/management/commands/seed_demo.py` | new |

## Code explained

### Show questions in the admin

`interview/admin.py`

```python
@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ["text", "role", "level", "created_at"]
    list_filter = ["role", "level"]
    search_fields = ["text", "key_points"]
```

- `list_display` chooses the columns.
- `list_filter` adds a filter on the right.
- `search_fields` adds a search box.

### Add the sample data

`interview/management/commands/seed_demo.py`

```python
def handle(self, *args, **options):
    for role_name, items in QUESTIONS.items():
        role, _ = Role.objects.get_or_create(name=role_name)
        for level, text, key_points in items:
            Question.objects.get_or_create(
                text=text, defaults={
                    "role": role, "level": level, "key_points": key_points}
            )
```

- `handle` runs when you call the command.
- `get_or_create` avoids duplicate rows.
- Each role has 8 questions in three levels.

## Expected output

- The terminal prints `Ready: 4 roles, 32 questions`
- Roles and Questions are listed in the admin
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

3. What does list_display control?

   <details><summary>Answer</summary>The columns shown in the admin list.</details>

---

Next: [Part 07](../part-07/README.md)
