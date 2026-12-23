"""Adds sample email templates. Safe to run many times.

{topic} is the subject of the email and {points} is the user's own answer.
"""
from django.core.management.base import BaseCommand

from mailhelper.models import EmailTemplate

# (name, intent, body)
TEMPLATES = [
    ("Reply to a complaint", "complaint",
     'Thank you for telling me about "{topic}". I understand the problem.\n\n{points}\n\n'
     "Please write to me again if the problem comes back."),
    ("Reply to a meeting invitation", "meeting",
     'Thank you for your email about "{topic}".\n\n{points}\n\nI look forward to our meeting.'),
    ("Reply to a leave request", "leave",
     "I have read your leave request.\n\n{points}\n\nPlease plan your pending work before the leave."),
    ("Reply to a question", "question",
     'Thank you for your question about "{topic}".\n\n{points}\n\n'
     "Please ask me if anything is not clear."),
    ("Reply to a thank you note", "thanks",
     "Thank you for your kind words.\n\n{points}\n\nI was happy to help."),
    ("General reply", "other",
     'Thank you for your email about "{topic}".\n\n{points}\n\n'
     "Please write to me if you need anything else."),
]


class Command(BaseCommand):
    help = "Add sample email templates"

    def handle(self, *args, **options):
        for name, intent, body in TEMPLATES:
            values = {"intent": intent, "body": body}
            EmailTemplate.objects.get_or_create(name=name, owner=None, defaults=values)
        count = EmailTemplate.objects.count()
        self.stdout.write(self.style.SUCCESS(f"Ready: {count} email templates"))
