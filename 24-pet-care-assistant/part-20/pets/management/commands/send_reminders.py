"""Run this once an hour or once a day with Windows Task Scheduler or cron."""
from django.core.management.base import BaseCommand
from django.utils import timezone

from pets.services.mail import send_reminder_mails


class Command(BaseCommand):
    help = "Send emails about pet care that is due"

    def handle(self, *args, **options):
        count = send_reminder_mails(timezone.now())
        self.stdout.write(self.style.SUCCESS(f"Emails sent: {count}"))
