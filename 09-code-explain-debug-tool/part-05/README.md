# Part 05: Models and migrations

**Project:** Code Explanation and Debug Tool | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create a database table that stores short Python programs, called snippets.

After this part you can:

- Write a Django model
- Choose the right field types
- Create and apply migrations

## The idea in simple words

A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved snippet is one new row.

- **Snippet:** A short piece of code. Our app saves snippets as plain text.
- **Field:** One column, such as short text, long text or a date.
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

1. Write the `Snippet` class in `codehelper/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and create one snippet with `Snippet.objects.create(...)`.
5. Type `Snippet.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `codehelper/migrations/0001_initial.py` | new |
| `codehelper/models.py` | changed |

## Code explained

### The fields of a snippet

`codehelper/models.py`

```python
class Snippet(models.Model):
    title = models.CharField(max_length=120)
    goal = models.CharField(
        "what should it do?", max_length=200, blank=True,
        help_text="Optional. Example: find the average of three marks",
    )
    code = models.TextField("Python code")
    created_at = models.DateTimeField(auto_now_add=True)
```

- `blank=True` means the goal may be empty.
- `help_text` is shown under the field in a form.
- `TextField` keeps the code with all its lines.

### Order and name

`codehelper/models.py`

```python
class Meta:
    ordering = ["-created_at", "-id"]

def __str__(self):
    return self.title
```

- The minus sign sorts newest first.
- `__str__` gives each snippet a readable name.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying codehelper.0001_initial... OK`
- The shell shows `<Snippet: Hello>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: codehelper_snippet` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `codehelper` is in `INSTALLED_APPS` and the file is saved. |
| Quotes give an error in the shell | Use double quotes outside and single quotes inside: `"print('Hello')"`. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. What is __str__ for?

   <details><summary>Answer</summary>It gives a readable name to the object.</details>

---

Next: [Part 06](../part-06/README.md)
