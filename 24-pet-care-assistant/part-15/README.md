# Part 15: Care history and reminder emails

**Project:** Pet Care Assistant | **Day 15 of 20** | Slides: `lesson-15.pptx` | Task: `TASK.txt`

## Goal

Save every finished job in a history, and write a command that sends reminder emails.

After this part you can:

- Save a history when something is done
- Send emails from Django
- Write a command that can run every day

## The idea in simple words

A milkman's notebook has one line for each delivery, and the bell reminds you in the morning. Our history is the notebook and the email is the bell.

- **Log:** A list of things that happened, with date and time.
- **Console email:** Django prints the email in the terminal. No email account is needed.
- **Scheduled command:** A program that the computer starts by itself, for example every morning.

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
python manage.py send_reminders
python manage.py runserver
```

Open http://127.0.0.1:8000/history/ in your browser.

## Build it yourself, step by step

1. Create the `CareLog` model and migrate.
2. Save a log in `complete`.
3. Create the Care history page.
4. Set the console email backend in settings.
5. Create the Email settings page and save your email.
6. Write `services/mail.py` and the `send_reminders` command.
7. Run `python manage.py send_reminders` and read the terminal.

## Files in this part

| File | Status |
|---|---|
| `config/settings.py` | changed |
| `pets/admin.py` | changed |
| `pets/forms.py` | changed |
| `pets/management/commands/send_reminders.py` | new |
| `pets/migrations/0005_care_log.py` | new |
| `pets/models.py` | changed |
| `pets/services/mail.py` | new |
| `pets/services/schedule.py` | changed |
| `pets/templates/pets/base.html` | changed |
| `pets/templates/pets/history.html` | new |
| `pets/templates/pets/reminder_list.html` | changed |
| `pets/urls.py` | changed |
| `pets/views.py` | changed |

## Code explained

### Save the history

`pets/services/schedule.py`

```python
def complete(reminder, now):
    """Marks the work as done. A repeating reminder moves to its next date."""
    reminder.pet.logs.create(kind=reminder.kind, title=reminder.title, done_at=now)
    if reminder.repeat == "none":
        reminder.done = True
    else:
        start = reminder.start_at or reminder.due_at
        reminder.due_at = next_due(start, reminder.repeat, max(now, reminder.due_at))
    reminder.save()
```

- The log keeps the title, so it stays correct later.
- Then the reminder moves to its next date, as before.

### Which reminders need an email?

`pets/services/mail.py`

```python
def due_reminders(now):
    """Overdue work and the next 24 hours, if we did not send a mail about it yet."""
    return Reminder.objects.filter(
        Q(mail_sent_for=None) | ~Q(mail_sent_for=F("due_at")),
        done=False, due_at__lt=now + timedelta(hours=24), pet__owner__isnull=False,
    ).exclude(pet__owner__email="").select_related("pet__owner")
```

- Overdue work and the next 24 hours.
- `mail_sent_for` makes sure that we send only one email for each date.
- Sample pets have no owner, so they get no emails.

### The command

`pets/management/commands/send_reminders.py`

```python
def handle(self, *args, **options):
    count = send_reminder_mails(timezone.now())
    self.stdout.write(self.style.SUCCESS(f"Emails sent: {count}"))
```

- The command is short. The real work is in `services/mail.py`.

## Expected output

- Every Done click adds one line to the history
- `send_reminders` prints the email in the terminal
- Running the command again prints `Emails sent: 0`

![Part 15 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `Emails sent: 0` the first time | Save your email in Email settings and add a reminder for the next 24 hours. |
| Nothing arrives in my real inbox | This is correct. The console backend only prints emails. |
| The same email comes again and again | Save `mail_sent_for` after sending. |

## Quick quiz

1. What does the console email backend do?

   <details><summary>Answer</summary>It prints emails in the terminal.</details>

2. Why do we copy the title into the log?

   <details><summary>Answer</summary>The history stays correct when the reminder is deleted.</details>

3. Why is the command not started by a page?

   <details><summary>Answer</summary>Nobody may open the page. A scheduler works without a visitor.</details>

---

Next: [Part 16](../part-16/README.md)
