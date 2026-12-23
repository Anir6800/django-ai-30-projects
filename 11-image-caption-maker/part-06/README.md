# Part 06: Admin panel and sample data

**Project:** Image Caption and Hashtag Maker | **Day 6 of 20** | Slides: `lesson-06.pptx` | Task: `TASK.txt`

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

1. Register both models in `captions/admin.py`.
2. Create the folders `captions/management/commands/`, each with an empty `__init__.py`.
3. Write `seed_demo.py`.
4. Run `python manage.py seed_demo`.
5. Run `python manage.py createsuperuser` and choose your own username and password.

## Files in this part

| File | Status |
|---|---|
| `captions/admin.py` | changed |
| `captions/management/__init__.py` | new |
| `captions/management/commands/__init__.py` | new |
| `captions/management/commands/seed_demo.py` | new |

## Code explained

### Show posts in the admin

`captions/admin.py`

```python
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ["title", "topic", "mood", "created_at"]
    list_filter = ["mood", "topic"]
    search_fields = ["title", "caption", "hashtags"]
```

- `list_display` chooses the columns.
- `list_filter` adds filters on the right.
- `search_fields` adds a search box.

### Add the sample data

`captions/management/commands/seed_demo.py`

```python
def handle(self, *args, **options):
    for name, hashtags in TOPICS.items():
        Topic.objects.get_or_create(name=name, defaults={"hashtags": hashtags})
    for title, topic_name, mood, caption in POSTS:
        topic = Topic.objects.get(name=topic_name)
        Post.objects.get_or_create(title=title, defaults={
            "topic": topic, "mood": mood, "caption": caption, "hashtags": topic.hashtags,
        })
```

- `handle` runs when you call the command.
- `get_or_create` avoids duplicate rows.
- Topics come first, because each post needs a topic.

## Expected output

- The terminal prints `Ready: 8 topics, 7 posts`
- Topics and Posts are listed in the admin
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

3. Why must the topics be added first?

   <details><summary>Answer</summary>Each post has a ForeignKey to a topic.</details>

---

Next: [Part 07](../part-07/README.md)
