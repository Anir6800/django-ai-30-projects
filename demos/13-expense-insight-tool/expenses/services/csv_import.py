"""Reads expenses from a CSV file. Good rows are used, bad rows are reported."""
import csv
import io
from datetime import datetime
from decimal import Decimal, InvalidOperation

from expenses.models import CATEGORIES, MAX_AMOUNT, Expense

MAX_ROWS = 500
COLUMNS = {"date", "category", "note", "amount"}


def read_csv(data):
    """Returns (rows, problems). Raises ValueError when the whole file is wrong."""
    try:
        text = data.decode("utf-8-sig")  # -sig removes a hidden mark that Excel adds
        reader = csv.DictReader(io.StringIO(text))
        lines = [(reader.line_num, line) for line in reader]
    except (UnicodeDecodeError, csv.Error):
        raise ValueError("Please save the file as CSV UTF-8.")
    if not COLUMNS <= set(reader.fieldnames or []):
        raise ValueError("The first line must be: date,category,note,amount")
    if len(lines) > MAX_ROWS:
        raise ValueError(f"Please import at most {MAX_ROWS} rows.")
    rows, problems = [], []
    for number, line in lines:
        try:
            rows.append(read_row(line))
        except ValueError as error:
            problems.append(f"Line {number}: {error}")
    return rows, problems


def read_row(line):
    category = (line["category"] or "").strip().lower()
    note = (line["note"] or "").strip()[:100]
    return {
        "date": read_date((line["date"] or "").strip()),
        "category": category if category in dict(CATEGORIES) else "other",
        "note": note or "No note",
        "amount": read_amount(line["amount"] or ""),
    }


def read_date(text):
    for pattern in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            continue
    raise ValueError("the date is not correct")


def read_amount(text):
    try:
        amount = Decimal(text.replace(",", "").strip())
    except InvalidOperation:
        raise ValueError("the amount is not a number")
    if not amount.is_finite() or not Decimal("0.01") <= amount <= MAX_AMOUNT:
        raise ValueError("the amount is too small or too big")
    return round(amount, 2)


def save_rows(user, rows):
    """Saves only new rows, so a file can be imported twice. Returns the number."""
    old = set(user.expenses.values_list("date", "note", "amount"))
    new = [row for row in rows if (row["date"], row["note"], row["amount"]) not in old]
    Expense.objects.bulk_create([Expense(owner=user, **row) for row in new])
    return len(new)
