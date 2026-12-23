"""Compares one month with the month before, with the budgets and with usual prices."""
from collections import defaultdict
from datetime import timedelta

from expenses.models import CATEGORIES

UNUSUAL_TIMES = 2  # unusual means more than 2 times the usual amount
MIN_OTHERS = 3  # we need at least 3 other expenses to know what is usual


def month_insights(user, month):
    """month is the first day of a month. Returns simple values that can be saved as JSON."""
    expenses = list(user.expenses.all())
    last_month = (month - timedelta(days=1)).replace(day=1)
    now, before = totals(expenses, month), totals(expenses, last_month)
    budgets = {budget.category: budget.amount for budget in user.budgets.all()}
    total, previous = sum(now.values()), sum(before.values())
    categories = [
        category_row(name, now[code], before[code], budgets.get(code))
        for code, name in CATEGORIES if now[code] or before[code]
    ]
    return {
        "month": f"{month:%Y-%m}",
        "label": f"{month:%B %Y}",
        "total": float(total),
        "previous": float(previous),
        "change": percent(total - previous, previous),
        "categories": sorted(categories, key=lambda row: -row["total"]),
        "over_budget": any(row["over"] for row in categories),
        "unusual": find_unusual(expenses, month),
    }


def totals(expenses, month):
    """Money spent in one month for each category."""
    result = defaultdict(int)
    for expense in expenses:
        if (expense.date.year, expense.date.month) == (month.year, month.month):
            result[expense.category] += expense.amount
    return result


def percent(part, whole):
    return round(part / whole * 100) if whole else None


def category_row(name, total, previous, budget):
    return {
        "name": name, "total": float(total), "previous": float(previous),
        "difference": float(total - previous),
        "budget": float(budget) if budget else None,
        "used": percent(total, budget) if budget else None,
        "over": bool(budget) and total > budget,
    }


def find_unusual(expenses, month):
    groups = defaultdict(list)
    for expense in expenses:
        groups[expense.category].append(expense)
    found = []
    for group in groups.values():
        whole = sum(expense.amount for expense in group)
        for expense in group:
            others = len(group) - 1
            if others < MIN_OTHERS or expense.date.replace(day=1) != month:
                continue
            usual = (whole - expense.amount) / others
            if expense.amount > UNUSUAL_TIMES * usual:
                found.append({
                    "note": expense.note, "category": expense.get_category_display(),
                    "amount": float(expense.amount), "usual": round(float(usual)),
                })
    return found
