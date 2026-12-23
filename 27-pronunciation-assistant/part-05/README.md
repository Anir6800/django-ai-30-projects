# Part 05: Models and migrations

**Project:** AI Language Pronunciation Assistant | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create database tables for languages and phrases using Python classes.

After this part you can:

- Write a Django model
- Link two tables with a ForeignKey
- Create and apply migrations

## The idea in simple words

A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.

- **Model:** A Python class that becomes one database table.
- **ForeignKey:** A link to another table. Many phrases belong to one language.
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

1. Write both classes in `speaking/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Language.objects.create(name="French")`.
5. Type `Language.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `speaking/migrations/0001_initial.py` | new |
| `speaking/models.py` | changed |

## Code explained

### The Language table

`speaking/models.py`

```python
class Language(models.Model):
    name = models.CharField(max_length=60, unique=True)
    code = models.CharField(
        max_length=10, default="en-IN",
        help_text="The browser uses this code. Example: en-IN, hi-IN, fr-FR",
    )
```

- `unique=True` stops two languages with the same name.
- `code` tells the browser which language to speak and hear.

### The Phrase table

`speaking/models.py`

```python
class Phrase(models.Model):
    LEVELS = [("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")]

    language = models.ForeignKey(Language, on_delete=models.CASCADE)
    level = models.CharField(max_length=10, choices=LEVELS, default="easy")
    text = models.CharField("phrase", max_length=200)
    meaning = models.CharField(max_length=200, help_text="The meaning in simple English")
    created_at = models.DateTimeField(auto_now_add=True)
```

- `choices` allows only the three levels.
- `ForeignKey` links each phrase to one language.
- `auto_now_add` saves the time automatically.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying speaking.0001_initial... OK`
- The shell shows `<QuerySet [<Language: French>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: speaking_language` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `speaking` is in `INSTALLED_APPS` and the file is saved. |
| `UNIQUE constraint failed` | A language with that name already exists. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. Why do we save a language code?

   <details><summary>Answer</summary>The browser needs it to speak and hear the right language.</details>

---

Next: [Part 06](../part-06/README.md)
