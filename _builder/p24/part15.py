import kit
from text import k

def code(o):
    o = k.ops(o)
    M, V, F, C = "pets/models.py", "pets/views.py", "pets/forms.py", "pets/services/schedule.py"
    o.append(M, '''

class CareLog(models.Model):
    """One finished piece of work. It stays even when the reminder is deleted."""
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE, related_name="logs")
    kind = models.CharField(max_length=10, choices=Kind.choices)
    title = models.CharField(max_length=80)
    done_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-done_at", "-id"]

    def __str__(self):
        return f"{self.title} for {self.pet}"
''')
    o.replace(M, '''    done = models.BooleanField(default=False)
''', '''    done = models.BooleanField(default=False)
    mail_sent_for = models.DateTimeField(null=True, editable=False)  # the due time of the last mail
''')
    o.migration("care_log")
    o.replace(C, '''    """Marks the work as done. A repeating reminder moves to its next date."""
''', '''    """Marks the work as done. A repeating reminder moves to its next date."""
    reminder.pet.logs.create(kind=reminder.kind, title=reminder.title, done_at=now)
''')
    o.write("pets/services/mail.py", '''
"""Sends one email to each user with all reminders that are due."""
from collections import defaultdict
from datetime import timedelta

from django.core.mail import send_mail
from django.db.models import F, Q
from django.utils import timezone

from pets.models import Reminder


def due_reminders(now):
    """Overdue work and the next 24 hours, if we did not send a mail about it yet."""
    return Reminder.objects.filter(
        Q(mail_sent_for=None) | ~Q(mail_sent_for=F("due_at")),
        done=False, due_at__lt=now + timedelta(hours=24), pet__owner__isnull=False,
    ).exclude(pet__owner__email="").select_related("pet__owner")


def send_reminder_mails(now):
    """Returns the number of emails."""
    by_user = defaultdict(list)
    for reminder in due_reminders(now):
        by_user[reminder.pet.owner].append(reminder)
    for user, reminders in by_user.items():
        lines = [f"- {timezone.localtime(r.due_at):%d %b, %I:%M %p}: {r}" for r in reminders]
        send_mail(
            subject=f"Pet care: {len(lines)} thing{'s' if len(lines) > 1 else ''} to do",
            message=f"Hello {user.username},\\n\\n" + "\\n".join(lines),
            from_email=None, recipient_list=[user.email],
        )
        for reminder in reminders:
            reminder.mail_sent_for = reminder.due_at
            reminder.save()
    return len(by_user)
''')
    o.write("pets/management/commands/send_reminders.py", '''
"""Run this once an hour or once a day with Windows Task Scheduler or cron."""
from django.core.management.base import BaseCommand
from django.utils import timezone

from pets.services.mail import send_reminder_mails


class Command(BaseCommand):
    help = "Send emails about pet care that is due"

    def handle(self, *args, **options):
        count = send_reminder_mails(timezone.now())
        self.stdout.write(self.style.SUCCESS(f"Emails sent: {count}"))
''')
    o.append("config/settings.py", '''
# While learning, emails are printed in the terminal and not really sent.
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
DEFAULT_FROM_EMAIL = 'Pet Care <petcare@example.com>'
''')
    o.append(F, '''

class EmailForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ["email"]
        help_texts = {"email": "We send your reminders here. Leave it empty to get no emails."}
''')
    o.replace(F, "from django.contrib.auth.forms import UserCreationForm\n", "from django.contrib.auth.forms import UserCreationForm\nfrom django.contrib.auth.models import User\n")
    o.replace(V, "import PetForm, ReminderForm, SignUpForm\nfrom .models import Pet, Reminder\n", "import EmailForm, PetForm, ReminderForm, SignUpForm\nfrom .models import CareLog, Pet, Reminder\n")
    o.append(V, '''

@login_required
def history(request):
    logs = CareLog.objects.filter(pet__owner=request.user).select_related("pet")
    return render(request, "pets/history.html", {"logs": logs})


@login_required
def email_settings(request):
    form = EmailForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Email settings saved.")
        return redirect("reminder_list")
    return render(request, "pets/form.html", {"form": form, "heading": "Email for reminders"})
''')
    o.replace("pets/urls.py", '''    path("reminders/", views''', '''    path("history/", views.history, name="history"),
    path("reminders/email/", views.email_settings, name="email_settings"),
    path("reminders/", views''')
    o.page("history", "Care history", '''
<h1 class="h3">Care history</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Done on</th><th>Pet</th><th>Work</th><th>Kind</th></tr></thead>
    <tbody>
      {% for log in logs %}
      <tr>
        <td>{{ log.done_at|date:"d M Y, h:i A" }}</td>
        <td><a href="{% url 'pet_detail' log.pet.pk %}">{{ log.pet }}</a></td>
        <td>{{ log.title }}</td>
        <td>{{ log.get_kind_display }}</td>
      </tr>
      {% empty %}
      <tr><td colspan="4">Nothing here yet. Mark a <a href="{% url 'reminder_list' %}">reminder</a> as done.</td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>''')
    o.replace("@T@reminder_list.html", '''<h1 class="h3">My reminders</h1>
''', '''<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">My reminders</h1>
  <a class="btn btn-outline-secondary btn-sm" href="{% url 'email_settings' %}">Email settings</a>
</div>
''')
    o.replace("@T@base.html", '''">Reminders</a></li>
''', '''">Reminders</a></li>
          <li class="nav-item"><a class="nav-link" href="{% url 'history' %}">History</a></li>
''')
    o.replace("pets/admin.py", "import Pet, Reminder\n", "import CareLog, Pet, Reminder\n")
    o.append("pets/admin.py", '''

@admin.register(CareLog)
class CareLogAdmin(admin.ModelAdmin):
    list_display = ["title", "pet", "kind", "done_at"]
    list_filter = ["kind"]
''')

LESSON = k.t(dict(
    title="Care history and reminder emails",
    goal="Save every finished job in a history, and write a command that sends reminder emails.",
    outcomes=["Save a history when something is done", "Send emails from Django", "Write a command that can run every day"],
    analogy="A milkman's notebook has one line for each delivery, and the bell reminds you in the morning. Our history is the notebook and the email is the bell.",
    concepts=[("Log", "A list of things that happened, with date and time."),
              ("Console email", "Django prints the email in the terminal. No email account is needed."),
              ("Scheduled command", "A program that the computer starts by itself, for example every morning.")],
    code=[("pets/services/schedule.py", "def complete", 9, "Save the history", ["The log keeps the title, so it stays correct later.", "Then the reminder moves to its next date, as before."]),
          ("pets/services/mail.py", "def due_reminders", 6, "Which reminders need an email?", ["Overdue work and the next 24 hours.", "`mail_sent_for` makes sure that we send only one email for each date.", "Sample pets have no owner, so they get no emails."]),
          ("pets/management/commands/send_reminders.py", "    def handle", 3, "The command", ["The command is short. The real work is in `services/mail.py`."])],
    run=kit.MIGRATE + ["python manage.py send_reminders", "python manage.py runserver"], open="http://127.0.0.1:8000/history/",
    build=["Create the `CareLog` model and migrate.", "Save a log in `complete`.", "Create the Care history page.", "Set the console email backend in settings.", "Create the Email settings page and save your email.", "Write `services/mail.py` and the `send_reminders` command.", "Run `python manage.py send_reminders` and read the terminal."],
    expected=["Every Done click adds one line to the history", "`send_reminders` prints the email in the terminal", "Running the command again prints `Emails sent: 0`"],
    mistakes=[("`Emails sent: 0` the first time", "Save your email in Email settings and add a reminder for the next 24 hours."),
              ("Nothing arrives in my real inbox", "This is correct. The console backend only prints emails."),
              ("The same email comes again and again", "Save `mail_sent_for` after sending.")],
    task=["Save a history line when a reminder is done.", "Show the history of the user's own pets.", "Print one email for each user in the terminal.", "Do not send the same reminder twice."],
    done=["The history shows date, pet and work", "The second run of send_reminders sends nothing"],
    extra="Start the command every morning with Windows Task Scheduler or cron.",
    quiz=[("What does the console email backend do?", "It prints emails in the terminal."),
          ("Why do we copy the title into the log?", "The history stays correct when the reminder is deleted."),
          ("Why is the command not started by a page?", "Nobody may open the page. A scheduler works without a visitor.")]))
