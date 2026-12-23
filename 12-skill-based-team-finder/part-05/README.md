# Part 05: Models and migrations

**Project:** Skill-Based Team Finder | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create database tables for skills and project ideas, and connect them with each other.

After this part you can:

- Write a Django model
- Connect two tables with a ManyToManyField
- Create and apply migrations

## The idea in simple words

A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.

- **Model:** A Python class that becomes one database table.
- **ManyToManyField:** One idea needs many skills, and one skill is needed by many ideas.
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

1. Write both classes in `teams/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and type `Skill.objects.create(name="Python")`.
5. Type `Skill.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `teams/migrations/0001_initial.py` | new |
| `teams/models.py` | changed |

## Code explained

### The Skill table

`teams/models.py`

```python
class Skill(models.Model):
    name = models.CharField(max_length=60, unique=True)
    category = models.CharField(max_length=60, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
```

- `unique=True` stops two skills with the same name.
- `blank=True` means the field may be empty.
- `__str__` gives the object a readable name.

### The ProjectIdea table

`teams/models.py`

```python
class ProjectIdea(models.Model):
    TOPICS = [
        ("web", "Web"), ("mobile", "Mobile apps"), ("ai", "AI and data"),
        ("games", "Games"), ("health", "Health"), ("education", "Education"),
        ("green", "Environment"),
    ]
    title = models.CharField(max_length=120)
    topic = models.CharField(max_length=20, choices=TOPICS)
    summary = models.TextField(help_text="What will you build, and who will use it?")
    skills = models.ManyToManyField(
        Skill, related_name="ideas", verbose_name="Skills needed")
    created_at = models.DateTimeField(auto_now_add=True)
```

- `choices` allows only the listed topics.
- `TextField` has no small length limit.
- `ManyToManyField` links an idea with many skills.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying teams.0001_initial... OK`
- The shell shows `<QuerySet [<Skill: Python>]>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: teams_skill` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `teams` is in `INSTALLED_APPS` and the file is saved. |
| `UNIQUE constraint failed` | A skill with that name already exists. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. When do we use a ManyToManyField?

   <details><summary>Answer</summary>When both sides can have many of the other, like ideas and skills.</details>

3. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

---

Next: [Part 06](../part-06/README.md)
