"""Makes one monthly report and saves it."""
from expenses.models import Report

from .ai import saving_tips
from .insights import month_insights


def run_report(user, month):
    data = month_insights(user, month)
    tips, source = saving_tips(data)
    return Report.objects.create(
        owner=user, month=month, data=data, tips=tips, source=source,
    )
