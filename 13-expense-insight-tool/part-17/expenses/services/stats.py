"""Numbers for the dashboard."""
from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth

from expenses.models import CATEGORIES


def dashboard_stats(user):
    numbers = user.expenses.aggregate(count=Count("id"), total=Sum("amount"))
    months = list(user.expenses.annotate(month=TruncMonth("date")).values("month")
                  .annotate(total=Sum("amount")).order_by("month"))
    groups = list(user.expenses.values("category")
                  .annotate(total=Sum("amount")).order_by("-total"))
    names = dict(CATEGORIES)
    return {
        "count": numbers["count"],
        "total": numbers["total"] or 0,
        "average": numbers["total"] / len(months) if months else 0,
        "month_chart": {
            "labels": [f"{row['month']:%b %Y}" for row in months[-12:]],
            "values": [float(row["total"]) for row in months[-12:]],
        },
        "category_chart": {
            "labels": [names[row["category"]] for row in groups],
            "values": [float(row["total"]) for row in groups],
        },
    }
