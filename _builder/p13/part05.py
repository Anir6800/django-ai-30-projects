from common import *


def code(o):
    o.write(M, '''
from django.db import models

CATEGORIES = [
    ("food", "Food"),
    ("rent", "Rent"),
    ("travel", "Travel"),
    ("study", "Study"),
    ("bills", "Bills"),
    ("shopping", "Shopping"),
    ("fun", "Fun"),
    ("health", "Health"),
    ("other", "Other"),
]


class Expense(models.Model):
    note = models.CharField("what did you buy?", max_length=100)
    category = models.CharField(max_length=10, choices=CATEGORIES, default="other")
    amount = models.DecimalField("amount in rupees", max_digits=10, decimal_places=2)
    date = models.DateField()

    class Meta:
        ordering = ["-date", "-id"]

    def __str__(self):
        return f"{self.note}: Rs. {self.amount}"
''')
    o.run("manage.py", "makemigrations", APP)


LESSON = dict(
    title="Models and migrations",
    goal="Create a database table that stores every expense.",
    outcomes=["Write a Django model", "Store money with DecimalField", "Create and apply migrations"],
    analogy="Many families keep a small notebook near the door. Each line has the date, the thing and the price. Our table is the same notebook, and each expense is one line.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("DecimalField", "Stores exact numbers. Use it for money, because a float can lose small amounts."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[(M, "class Expense", 5, "The fields of an expense", ["`choices` allows only categories from our list.", "`decimal_places=2` keeps the paise."]),
          (M, "class Meta", 5, "Order and name", ["The minus sign sorts newest first.", "`__str__` gives each expense a readable name."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write `CATEGORIES` and the `Expense` class in `expenses/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and create one expense with `Expense.objects.create(...)`.", "Type `Expense.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying expenses.0001_initial... OK`", "The shell shows `<Expense: Tea: Rs. 20.00>`", "The website itself looks the same today"],
    mistakes=[("`no such table: expenses_expense`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `expenses` is in `INSTALLED_APPS` and the file is saved."),
              ("`value has an invalid date format`", "Write dates as year-month-day, for example `2026-11-01`.")],
    task=["Create an Expense model with note, category, amount and date.", "Use DecimalField for the amount.", "Make and apply the migration.", "Add three expenses using the Django shell."],
    done=["The migration file exists", "Expense.objects.count() returns 3"],
    extra="In the shell, type 0.1 + 0.2 and look at the answer. This is why we do not use float for money.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("Why DecimalField and not FloatField?", "Decimal keeps money exact.")])
code, LESSON = part(code, LESSON)
