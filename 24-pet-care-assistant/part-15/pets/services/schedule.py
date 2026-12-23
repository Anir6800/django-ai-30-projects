"""Decides what is due now and calculates the next date of a repeating reminder."""
import calendar
from datetime import timedelta

from django.utils import timezone

GROUPS = ["Overdue", "Today", "Next 7 days", "Later"]


def group_name(due_at, now):
    """Which part of the to-do list a reminder belongs to."""
    if due_at < now:
        return "Overdue"
    days = (timezone.localtime(due_at).date() - timezone.localtime(now).date()).days
    if days == 0:
        return "Today"
    return "Next 7 days" if days <= 7 else "Later"


def add_months(moment, months):
    """31 January plus 1 month is 28 or 29 February, the last day of the short month."""
    index = moment.month - 1 + months
    year, month = moment.year + index // 12, index % 12 + 1
    day = min(moment.day, calendar.monthrange(year, month)[1])
    return moment.replace(year=year, month=month, day=day)


def step_forward(start, repeat, count):
    if repeat == "daily":
        return start + timedelta(days=count)
    if repeat == "weekly":
        return start + timedelta(weeks=count)
    return add_months(start, count if repeat == "monthly" else 12 * count)


def next_due(start, repeat, after):
    """The first date of the series that comes after the given time.

    We always count from the start. So 31 January, 28 February, 31 March stays correct.
    """
    start, count = timezone.localtime(start), 1
    while step_forward(start, repeat, count) <= after:
        count += 1
    return step_forward(start, repeat, count)


def complete(reminder, now):
    """Marks the work as done. A repeating reminder moves to its next date."""
    reminder.pet.logs.create(kind=reminder.kind, title=reminder.title, done_at=now)
    if reminder.repeat == "none":
        reminder.done = True
    else:
        start = reminder.start_at or reminder.due_at
        reminder.due_at = next_due(start, reminder.repeat, max(now, reminder.due_at))
    reminder.save()


def group_reminders(reminders, now):
    """[("Overdue", [...]), ("Today", [...]), ...] without empty groups."""
    groups = {name: [] for name in GROUPS}
    for reminder in reminders:
        groups[group_name(reminder.due_at, now)].append(reminder)
    return [(name, items) for name, items in groups.items() if items]
