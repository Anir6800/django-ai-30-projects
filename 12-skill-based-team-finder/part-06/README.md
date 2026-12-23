# Part 06: Admin panel and sample data

**Project:** Skill-Based Team Finder | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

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

1. Register both models in `teams/admin.py`.
2. Create the folders `teams/management/commands/`, each with an empty `__init__.py`.
3. Write `seed_demo.py`.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `teams/admin.py` | changed |
| `teams/management/__init__.py` | new |
| `teams/management/commands/__init__.py` | new |
| `teams/management/commands/seed_demo.py` | new |

## Code explained

### Show ideas in the admin

`teams/admin.py`

```python
@admin.register(ProjectIdea)
class ProjectIdeaAdmin(admin.ModelAdmin):
    list_display = ["title", "topic", "created_at"]
    list_filter = ["topic"]
    search_fields = ["title", "summary"]
    filter_horizontal = ["skills"]
```

- `list_display` chooses the columns.
- `list_filter` adds a filter on the right.
- `filter_horizontal` makes choosing many skills easy.

### Add the sample data

`teams/management/commands/seed_demo.py`

```python
def handle(self, *args, **options):
    for category, names in SKILLS.items():
        for name in names:
            Skill.objects.get_or_create(name=name, defaults={"category": category})
    for title, topic, skills, summary in IDEAS:
        idea, _ = ProjectIdea.objects.get_or_create(
            title=title, defaults={"topic": topic, "summary": summary}
        )
        idea.skills.set(Skill.objects.filter(name__in=skills))
```

- `handle` runs when you call the command.
- `get_or_create` avoids duplicate rows.
- `skills.set` connects the idea with its skills.

## Expected output

- The terminal prints `Ready: 24 skills, 6 ideas`
- Skills and Project ideas are listed in the admin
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
