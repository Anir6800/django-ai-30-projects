from datetime import date
from pathlib import Path
from django.contrib.auth.models import User
from expenses.services.csv_import import read_csv, save_rows
from expenses.services.reports import run_report

user = User.objects.create_user("demo", password="demo-pass-123")
save_rows(user, read_csv(Path("samples/expenses.csv").read_bytes())[0])
for category, amount in [("food", 2500), ("shopping", 1000), ("travel", 600), ("study", 500), ("fun", 400)]:
    user.budgets.create(category=category, amount=amount)
for month in (9, 10, 11):
    run_report(user, date(2026, month, 1))
