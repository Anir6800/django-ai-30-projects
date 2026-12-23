# Part 05: Models and migrations

**Project:** AI Mock Interview Room | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create database tables for job roles and interview questions using Python classes.

After this part you can:

- Write a Django model
- Link two tables with a ForeignKey
- Create and apply migrations

## The idea in simple words

A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.

- **Model:** A Python class that becomes one database table.
- **ForeignKey:** A link to another table. Many questions belong to one role.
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

1. Write both classes in `interview/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Role.objects.create(name="Python Developer")`.
5. Type `Role.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `interview/migrations/0001_initial.py` | new |
| `interview/models.py` | changed |

## Code explained

### The Role table

`interview/models.py`

```python
class Role(models.Model):
    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ["name"]
```

- `unique=True` stops two roles with the same name.
- `ordering` sorts the roles by name.

### The Question table

`interview/models.py`

```python
class Question(models.Model):
    LEVELS = [("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")]

    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    level = models.CharField(max_length=10, choices=LEVELS, default="easy")
    text = models.CharField("question", max_length=250)
    key_points = models.TextField(
        help_text="Points a good answer has, separated by commas. "
                  "Use / for another name. Example: primary key/pk, unique",
    )
    created_at = models.DateTimeField(auto_now_add=True)
```

- `choices` allows only the three levels.
- `key_points` holds what a good answer should say.
- The slash lets us accept another name, such as pk.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying interview.0001_initial... OK`
- The shell shows `<QuerySet [<Role: Python Developer>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: interview_role` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `interview` is in `INSTALLED_APPS` and the file is saved. |
| `UNIQUE constraint failed` | A role with that name already exists. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. What does a ForeignKey do?

   <details><summary>Answer</summary>It links a row to one row of another table.</details>

---

Next: [Part 06](../part-06/README.md)
