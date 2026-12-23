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
            message=f"Hello {user.username},\n\n" + "\n".join(lines),
            from_email=None, recipient_list=[user.email],
        )
        for reminder in reminders:
            reminder.mail_sent_for = reminder.due_at
            reminder.save()
    return len(by_user)
