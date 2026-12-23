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
            Expense.objects.get_or_create(note=note, date=date, owner=None, defaults=values)
        self.stdout.write(self.style.SUCCESS(f"Ready: {Expense.objects.count()} expenses"))
