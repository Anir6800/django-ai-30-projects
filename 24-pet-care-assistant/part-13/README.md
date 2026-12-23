# Part 13: Main logic: overdue and next date

**Project:** Pet Care Assistant | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Sort reminders into Overdue, Today and Later, and calculate the next date when the work is done.

After this part you can:

- Compare dates and times
- Calculate daily, weekly, monthly and yearly dates
- Handle short months correctly

## The idea in simple words

Think of a house help who checks the wall calendar each morning: this is late, this is for today, this can wait. After each job, the next date is written down.

- **Overdue:** The due time is over and the work is not done.
- **Series:** Dates that repeat, for example every month from the same start.
- **Edge case:** A rare situation that breaks simple code, such as 31 January plus one month.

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
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/reminders/ in your browser.

## Build it yourself, step by step

1. Add `start_at` and `done` to `Reminder` and migrate.
2. Write `services/schedule.py`.
3. Create the My reminders page with groups.
4. Add a Done button that uses POST.
5. Show a coloured badge on the pet page.

## Files in this part

| File | Status |
|---|---|
| `pets/migrations/0004_reminder_done.py` | new |
| `pets/models.py` | changed |
| `pets/services/__init__.py` | new |
| `pets/services/schedule.py` | new |
| `pets/templates/pets/_group_badge.html` | new |
| `pets/templates/pets/base.html` | changed |
| `pets/templates/pets/pet_detail.html` | changed |
| `pets/templates/pets/reminder_list.html` | new |
| `pets/urls.py` | changed |
| `pets/views.py` | changed |

## Code explained

### Late, today or later?

`pets/services/schedule.py`

```python
def group_name(due_at, now):
    """Which part of the to-do list a reminder belongs to."""
    if due_at < now:
        return "Overdue"
    days = (timezone.localtime(due_at).date() - timezone.localtime(now).date()).days
    if days == 0:
        return "Today"
    return "Next 7 days" if days <= 7 else "Later"
```

- `<` compares two times.
- We use the Indian date to decide what `today` means.

### Add months safely

`pets/services/schedule.py`

```python
def add_months(moment, months):
    """31 January plus 1 month is 28 or 29 February, the last day of the short month."""
    index = moment.month - 1 + months
    year, month = moment.year + index // 12, index % 12 + 1
    day = min(moment.day, calendar.monthrange(year, month)[1])
    return moment.replace(year=year, month=month, day=day)
```

- `//` and `%` move into the next year when needed.
- `min` takes the last day when the month is short.

### Mark as done

`pets/services/schedule.py`

```python
def complete(reminder, now):
    """Marks the work as done. A repeating reminder moves to its next date."""
    if reminder.repeat == "none":
        reminder.done = True
    else:
        start = reminder.start_at or reminder.due_at
        reminder.due_at = next_due(start, reminder.repeat, max(now, reminder.due_at))
    reminder.save()
```

- A one-time reminder is finished.
- A repeating reminder moves to a later date.

## Expected output

- Reminders are in groups: Overdue, Today, Next 7 days, Later
- Done on a daily reminder moves it to the next day
- Done on a one-time reminder removes it from the list

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `day is out of range for month` | 31 February does not exist. Use `add_months`. |
| A monthly reminder moves from 31 to 28 for ever | Always count from `start_at`, not from the last date. |
| After a holiday, Done must be pressed many times | Jump to the first date after now, as `next_due` does. |

## Quick quiz

1. What is 31 March plus one month?

   <details><summary>Answer</summary>30 April, because April has 30 days.</details>

2. Why do we keep start_at?

   <details><summary>Answer</summary>To count every date from the same first day.</details>

3. What happens to a one-time reminder after Done?

   <details><summary>Answer</summary>It is marked as done and leaves the list.</details>

---

Next: [Part 14](../part-14/README.md)
