# Part 05: Models and migrations

**Project:** Personal Expense Insight Tool | **Day 5 of 20** | Slides: `lesson-05.pptx` | Task: `TASK.txt`

## Goal

Create a database table that stores every expense.

After this part you can:

- Write a Django model
- Store money with DecimalField
- Create and apply migrations

## The idea in simple words

Many families keep a small notebook near the door. Each line has the date, the thing and the price. Our table is the same notebook, and each expense is one line.

- **Model:** A Python class that becomes one database table.
- **DecimalField:** Stores exact numbers. Use it for money, because a float can lose small amounts.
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

1. Write `CATEGORIES` and the `Expense` class in `expenses/models.py`.
2. Run `python manage.py makemigrations`.
3. Run `python manage.py migrate`.
4. Open `python manage.py shell` and create one expense with `Expense.objects.create(...)`.
5. Type `Expense.objects.all()` to see it.

## Files in this part

| File | Status |
|---|---|
| `expenses/migrations/0001_initial.py` | new |
| `expenses/models.py` | changed |

## Code explained

### The fields of an expense

`expenses/models.py`

```python
class Expense(models.Model):
    note = models.CharField("what did you buy?", max_length=100)
    category = models.CharField(max_length=10, choices=CATEGORIES, default="other")
    amount = models.DecimalField("amount in rupees", max_digits=10, decimal_places=2)
    date = models.DateField()
```

- `choices` allows only categories from our list.
- `decimal_places=2` keeps the paise.

### Order and name

`expenses/models.py`

```python
class Meta:
    ordering = ["-date", "-id"]

def __str__(self):
    return f"{self.note}: Rs. {self.amount}"
```

- The minus sign sorts newest first.
- `__str__` gives each expense a readable name.

## Expected output

- `makemigrations` creates `0001_initial.py`
- `migrate` prints `Applying expenses.0001_initial... OK`
- The shell shows `<Expense: Tea: Rs. 20.00>`
- The website itself looks the same today

![Part 5 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `no such table: expenses_expense` | You forgot `python manage.py migrate`. |
| `No changes detected` | Check that `expenses` is in `INSTALLED_APPS` and the file is saved. |
| `value has an invalid date format` | Write dates as year-month-day, for example `2026-11-01`. |

## Quick quiz

1. What does one model class become?

   <details><summary>Answer</summary>One database table.</details>

2. Difference between makemigrations and migrate?

   <details><summary>Answer</summary>The first writes the change file; the second applies it to the database.</details>

3. Why DecimalField and not FloatField?

   <details><summary>Answer</summary>Decimal keeps money exact.</details>

---

Next: [Part 06](../part-06/README.md)
