# Part 05: Models and migrations

**Project:** AI Email Reply Generator | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create a database table that stores ready texts for email replies.

After this part you can:

- Write a Django model
- Use a fixed list of choices
- Create and apply migrations

## The idea in simple words

An email template is like a leave form in a school office. The polite words are already printed. You only fill in the empty places.

- **Model:** A Python class that becomes one database table.
- **Choices:** A fixed list of allowed values, such as Meeting or Complaint.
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

1. Write `INTENTS` and the `EmailTemplate` class in `mailhelper/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and create one with `EmailTemplate.objects.create(...)`.
5. Type `EmailTemplate.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `mailhelper/migrations/0001_initial.py` | new |
| `mailhelper/models.py` | changed |

## Code explained

### Kinds of email

`mailhelper/models.py`

```python
INTENTS = [
    ("complaint", "Complaint"),
    ("meeting", "Meeting"),
    ("leave", "Leave request"),
    ("question", "Question"),
    ("thanks", "Thank you note"),
    ("other", "Other"),
]
```

- Each pair has a short code for the database and a text for people.
- `Intent` means what the writer of the email wants.

### The fields of a template

`mailhelper/models.py`

```python
class EmailTemplate(models.Model):
    name = models.CharField(max_length=80)
    intent = models.CharField(
        "for this kind of email", max_length=12, choices=INTENTS, default="other")
    body = models.TextField("main text")
    created_at = models.DateTimeField(auto_now_add=True)
```

- `choices` allows only values from the list.
- `TextField` has no small length limit.

### Order and name

`mailhelper/models.py`

```python
class Meta:
    ordering = ["intent", "name"]

def __str__(self):
    return self.name
```

- Templates are sorted by kind and then by name.
- `__str__` gives each template a readable name.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying mailhelper.0001_initial... OK`
- The shell shows `<EmailTemplate: Test>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: mailhelper_emailtemplate` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `mailhelper` is in `INSTALLED_APPS` and the file is saved. |
| An email template and an HTML template sound the same | An HTML template makes a web page. Our email template is a row in the database. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. Why do we use choices for the intent?

   <details><summary>Answer</summary>So nobody can save a kind of email that our code does not know.</details>

---

Next: [Part 06](../part-06/README.md)
