from common import *


def code(o):
    o.write(A, '''
from django.contrib import admin

from .models import Expense


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ["note", "category", "amount", "date"]
    list_filter = ["category"]
    search_fields = ["note"]
''')
    o.write("expenses/management/__init__.py", "")
    o.write("expenses/management/commands/__init__.py", "")
    o.write(SEED, '''
"""Adds sample expenses. Safe to run many times. All numbers are invented."""
from django.core.management.base import BaseCommand

from expenses.models import Expense

# (date, category, note, amount)
EXPENSES = [
    ("2026-11-01", "rent", "Hostel rent", 4500),
    ("2026-11-02", "travel", "Bus pass", 450),
    ("2026-11-04", "food", "Groceries", 1150),
    ("2026-11-10", "food", "Canteen lunch", 980),
    ("2026-11-16", "shopping", "Winter jacket", 2800),
    ("2026-11-21", "study", "Project printing", 260),
    ("2026-11-25", "fun", "Movie ticket", 300),
    ("2026-11-28", "bills", "Phone recharge", 299),
]


class Command(BaseCommand):
    help = "Add sample expenses"

    def handle(self, *args, **options):
        for date, category, note, amount in EXPENSES:
            values = {"category": category, "amount": amount}
            Expense.objects.get_or_create(note=note, date=date, defaults=values)
        self.stdout.write(self.style.SUCCESS(f"Ready: {Expense.objects.count()} expenses"))
''')


LESSON = dict(
    title="Admin panel and sample data",
    goal="Manage expenses in Django's admin panel and fill the database with one command.",
    outcomes=["Create an admin user", "Register a model in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[(A, "@admin.register(Expense)", 5, "Show expenses in the admin", ["`list_display` chooses the columns.", "`list_filter` adds a filter for the category."]),
          (SEED, "def handle", 5, "Add the sample data", ["`handle` runs when you call the command.", "`get_or_create` avoids duplicate rows.", "`defaults` is used only when a new row is made."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open=URL + "admin/",
    build=["Register `Expense` in `expenses/admin.py`.", "Create the folders `expenses/management/commands/`. `management` and `commands` each need an empty `__init__.py`.", "Write `seed_demo.py` with 8 invented expenses.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 8 expenses`", "The admin lists the expenses with category and amount", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Expenses are missing in the admin", "Register the model in `admin.py` and restart the server.")],
    task=["Register Expense in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds 8 expenses.", "Add one more expense from the admin panel."],
    done=["You can filter expenses by category in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add date_hierarchy = \"date\" to ExpenseAdmin and see what changes.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("What does list_filter add?", "A filter box beside the admin list.")])
code, LESSON = part(code, LESSON)
