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
            Draft.objects.get_or_create(title=title, owner=None, defaults={"text": text})
        self.stdout.write(self.style.SUCCESS(f"Ready: {Draft.objects.count()} drafts"))
