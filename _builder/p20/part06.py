from common import *


def code(o):
    o.write(A, '''
from django.contrib import admin

from .models import EmailTemplate


@admin.register(EmailTemplate)
class EmailTemplateAdmin(admin.ModelAdmin):
    list_display = ["name", "intent", "created_at"]
    list_filter = ["intent"]
    search_fields = ["name", "body"]
''')
    o.write("mailhelper/management/__init__.py", "")
    o.write("mailhelper/management/commands/__init__.py", "")
    o.write(SEED, '''
"""Adds sample email templates. Safe to run many times.

{topic} is the subject of the email and {points} is the user's own answer.
"""
from django.core.management.base import BaseCommand

from mailhelper.models import EmailTemplate

# (name, intent, body)
TEMPLATES = [
    ("Reply to a complaint", "complaint",
     'Thank you for telling me about "{topic}". I understand the problem.\\n\\n{points}\\n\\n'
     "Please write to me again if the problem comes back."),
    ("Reply to a meeting invitation", "meeting",
     'Thank you for your email about "{topic}".\\n\\n{points}\\n\\nI look forward to our meeting.'),
    ("Reply to a leave request", "leave",
     "I have read your leave request.\\n\\n{points}\\n\\nPlease plan your pending work before the leave."),
    ("Reply to a question", "question",
     'Thank you for your question about "{topic}".\\n\\n{points}\\n\\n'
     "Please ask me if anything is not clear."),
    ("Reply to a thank you note", "thanks",
     "Thank you for your kind words.\\n\\n{points}\\n\\nI was happy to help."),
    ("General reply", "other",
     'Thank you for your email about "{topic}".\\n\\n{points}\\n\\n'
     "Please write to me if you need anything else."),
]


class Command(BaseCommand):
    help = "Add sample email templates"

    def handle(self, *args, **options):
        for name, intent, body in TEMPLATES:
            values = {"intent": intent, "body": body}
            EmailTemplate.objects.get_or_create(name=name, defaults=values)
        count = EmailTemplate.objects.count()
        self.stdout.write(self.style.SUCCESS(f"Ready: {count} email templates"))
''')


LESSON = dict(
    title="Admin panel and sample data",
    goal="Manage email templates in Django's admin panel and fill the database with one command.",
    outcomes=["Create an admin user", "Register a model in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[(A, "@admin.register(EmailTemplate)", 5, "Show templates in the admin", ["`list_display` chooses the columns.", "`list_filter` adds a filter for the kind of email."]),
          (SEED, '    ("Reply to a complaint"', 4, "One sample template", ["`{topic}` and `{points}` are empty places. Our app fills them on Day 13.", "`\\n\\n` starts a new paragraph."]),
          (SEED, "def handle", 6, "Add the sample data", ["`handle` runs when you call the command.", "`get_or_create` avoids duplicate rows."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open=URL + "admin/",
    build=["Register `EmailTemplate` in `mailhelper/admin.py`.", "Create the folders `mailhelper/management/commands/`. `management` and `commands` each need an empty `__init__.py`.", "Write `seed_demo.py` with one template for each kind of email.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 6 email templates`", "The admin lists the templates with name and kind", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Templates are missing in the admin", "Register the model in `admin.py` and restart the server.")],
    task=["Register EmailTemplate in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds 6 email templates.", "Add one more template from the admin panel."],
    done=["You can filter templates by kind in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add a second template for questions, for example a very short one.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("What does list_filter add?", "A filter box beside the admin list.")])
code, LESSON = part(code, LESSON)
