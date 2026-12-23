# Part 05: Models and migrations

**Project:** Image Caption and Hashtag Maker | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create database tables for topics and posts using Python classes.

After this part you can:

- Write a Django model
- Link two tables with a ForeignKey
- Create and apply migrations

## The idea in simple words

Think of a photo album. The labels such as Travel or Food are the topics. Each photo page is a post, and every page has one label.

- **Model:** A Python class that becomes one database table.
- **ForeignKey:** A link between tables. One topic can have many posts.
- **Migration:** A saved list of database changes that Django can apply.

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
python manage.py shell
```

Open http://127.0.0.1:8000/ in your browser.

## Build it yourself, step by step

1. Write both classes in `captions/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Topic.objects.create(name="Travel", hashtags="#travel #trip")`.
5. Type `Topic.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `captions/migrations/0001_initial.py` | new |
| `captions/models.py` | changed |

## Code explained

### The Topic table

`captions/models.py`

```python
class Topic(models.Model):
    name = models.CharField(max_length=40, unique=True)
    hashtags = models.CharField(max_length=200, help_text="Example: #travel #trip")
```

- `unique=True` stops two topics with the same name.
- `hashtags` keeps ready tags for each topic.

### The Post table

`captions/models.py`

```python
class Post(models.Model):
    title = models.CharField(max_length=80, help_text="Example: Sunset on the hill")
    topic = models.ForeignKey(Topic, on_delete=models.PROTECT)
    mood = models.CharField(max_length=10, choices=MOODS)
    caption = models.TextField(blank=True, max_length=300)
    hashtags = models.CharField(blank=True, max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)
```

- `mood` allows only the four values in `MOODS`.
- `caption` may be empty, because the app will suggest one later.
- `PROTECT` stops us from deleting a topic that is in use.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying captions.0001_initial... OK`
- The shell shows `<QuerySet [<Topic: Travel>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: captions_topic` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `captions` is in `INSTALLED_APPS` and the file is saved. |
| `UNIQUE constraint failed` | A topic with that name already exists. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. What does a ForeignKey do?

   <details><summary>Answer</summary>It links a row to a row in another table.</details>

3. What does blank=True mean?

   <details><summary>Answer</summary>The field may stay empty in a form.</details>

---

Next: [Part 06](../part-06/README.md)
