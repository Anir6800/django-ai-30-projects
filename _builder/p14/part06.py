from common import *


def code(o):
    o.write(A, '''
from django.contrib import admin

from .models import Draft


@admin.register(Draft)
class DraftAdmin(admin.ModelAdmin):
    list_display = ["title", "text", "created_at"]
    search_fields = ["title", "text"]
''')
    o.write("writer/management/__init__.py", "")
    o.write("writer/management/commands/__init__.py", "")
    o.write(SEED, '''
"""Adds sample drafts with common mistakes. Safe to run many times. All texts are invented."""
from django.core.management.base import BaseCommand

from writer.models import Draft

# (title, text)
DRAFTS = [
    ("Leave request to a teacher",
     "hi mam, i can't come to college on monday because i have fever. i will  submit the the "
     "assignment on tuesday. thanks"),
    ("Internship email",
     "hey, i am a third year student and i wanna join your company as an intern. i know python and "
     "django alot. pls reply asap"),
    ("Hostel complaint",
     "The water supply is stopped since friday ,so all students are facing problem. We should of "
     "recieved a notice. Please discuss about it with the plumber."),
    ("Project report paragraph",
     "In order to utilize the library data, we commenced the work in July. Approximately 200 records "
     "were checked prior to the final test. The result demonstrates numerous small errors."),
    ("Invitation to a friend",
     "Dear Sir or Madam, kindly attend my birthday party on sunday. I do not require any gift. "
     "Please confirm at your earliest convenience."),
    ("Thank you note",
     "Thank you for your help with the science project. We finished it on time."),
]


class Command(BaseCommand):
    help = "Add sample drafts"

    def handle(self, *args, **options):
        for title, text in DRAFTS:
            Draft.objects.get_or_create(title=title, defaults={"text": text})
        self.stdout.write(self.style.SUCCESS(f"Ready: {Draft.objects.count()} drafts"))
''')


LESSON = dict(
    title="Admin panel and sample data",
    goal="Manage drafts in Django's admin panel and fill the database with one command.",
    outcomes=["Create an admin user", "Register a model in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[(A, "@admin.register(Draft)", 4, "Show drafts in the admin", ["`list_display` chooses the columns.", "`search_fields` adds a search box."]),
          (SEED, "def handle", 4, "Add the sample data", ["`handle` runs when you call the command.", "`get_or_create` avoids duplicate rows.", "The samples have mistakes on purpose. Our app will fix them later."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open=URL + "admin/",
    build=["Register `Draft` in `writer/admin.py`.", "Create the folders `writer/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py` with 6 invented drafts.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 6 drafts`", "The admin lists the drafts with title and text", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Drafts are missing in the admin", "Register the model in `admin.py` and restart the server.")],
    task=["Register Draft in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds 6 drafts.", "Add one more draft from the admin panel."],
    done=["You can search drafts in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add 2 more drafts with mistakes that you often see in messages.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("What does list_display control?", "The columns shown in the admin list.")])
code, LESSON = part(code, LESSON)
