# Part 05: Models and migrations

**Project:** Fake Product Review Detector | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create a database table for product reviews using a Python class.

After this part you can:

- Write a Django model
- Choose the right field types
- Create and apply migrations

## The idea in simple words

A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved review is one new row.

- **Model:** A Python class that becomes one database table.
- **Choices:** A fixed list of allowed values, such as ratings from 1 to 5.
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

1. Write the `Review` class in `reviews/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and create one review with `Review.objects.create(...)`.
5. Type `Review.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `reviews/migrations/0001_initial.py` | new |
| `reviews/models.py` | changed |

## Code explained

### The fields of a review

`reviews/models.py`

```python
RATINGS = [(5, "5 - Excellent"), (4, "4 - Good"), (3, "3 - Okay"),
           (2, "2 - Poor"), (1, "1 - Bad")]

product = models.CharField(max_length=120)
rating = models.PositiveSmallIntegerField(choices=RATINGS, default=5)
text = models.TextField("review text")
created_at = models.DateTimeField(auto_now_add=True)
```

- `choices` allows only ratings from 1 to 5.
- `TextField` has no small length limit.
- `auto_now_add` saves the time automatically.

### Order and name

`reviews/models.py`

```python
class Meta:
    ordering = ["-created_at", "-id"]

def __str__(self):
    return f"{self.product} ({self.rating}/5) #{self.pk}"
```

- The minus sign sorts newest first.
- `__str__` gives each review a readable name.
- `self.pk` is the row number. It is useful when two reviews look the same.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying reviews.0001_initial... OK`
- The shell shows `<Review: ZenBeat Earbuds (4/5) #1>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: reviews_review` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `reviews` is in `INSTALLED_APPS` and the file is saved. |
| `NOT NULL constraint failed` | Give a value for every field that has no default. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. What is __str__ for?

   <details><summary>Answer</summary>It gives a readable name to the object.</details>

---

Next: [Part 06](../part-06/README.md)
