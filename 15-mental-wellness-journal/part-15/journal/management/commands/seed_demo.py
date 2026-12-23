"""Adds safe activities and invented sample entries. Safe to run many times."""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from journal.models import Activity, Entry

# title, minutes, lowest mood, highest mood, steps
ACTIVITIES = [
    ("Drink a glass of water", 1, 1, 5, "Sit down and drink it slowly."),
    ("Slow breathing", 3, 1, 4, "Breathe in while you count to 4, breathe out while you count to 6. Repeat ten times."),
    ("Name five things", 3, 1, 3, "Look around and name five things you see, four you hear and three you can touch."),
    ("Message a friend", 5, 1, 5, "Send a short hello to someone you trust. It can be about anything."),
    ("Listen to one song", 5, 1, 5, "Choose a song you like and only listen."),
    ("Tidy one small place", 10, 2, 5, "Clear one corner of the table. Stop when it is done."),
    ("Short walk", 10, 2, 5, "Walk outside at an easy speed and look at the sky and trees."),
    ("Write three thank-yous", 10, 3, 5, "Write down three small things that were nice this week."),
    ("Draw anything", 15, 2, 5, "Draw shapes or a face. It does not have to look good."),
    ("Plan one nice thing", 10, 3, 5, "Plan a small thing you look forward to, and choose a day for it."),
]

# days ago, mood, feelings, text
ENTRIES = [
    (0, 4, ["calm", "thankful"], "Slept well and had tea with friends before class. The morning felt slow and nice."),
    (1, 3, ["tired"], "A long day with two practicals. Went for a short walk in the evening."),
    (3, 2, ["worried"], "The exam timetable came out. I could not sleep and kept checking the syllabus."),
    (4, 4, ["proud"], "Finished my project report. My friends liked the design."),
    (6, 5, ["happy", "thankful"], "Cricket with friends in the evening, then a long call with my sister."),
    (8, 2, ["tired", "lonely"], "Stayed alone in the room. Worked on exam notes and did not sleep enough."),
    (10, 3, ["calm"], "Quiet Sunday. Cleaned my desk and listened to old songs."),
    (12, 4, ["happy"], "Good walk by the lake and a funny film at night."),
]


class Command(BaseCommand):
    help = "Add activities and sample entries"

    def handle(self, *args, **options):
        for title, minutes, lowest, highest, steps in ACTIVITIES:
            Activity.objects.get_or_create(title=title, defaults={
                "minutes": minutes, "lowest_mood": lowest, "highest_mood": highest, "steps": steps,
            })
        today = timezone.localdate()
        for days_ago, mood, feelings, text in ENTRIES:
            Entry.objects.update_or_create(text=text, owner=None, defaults={
                "date": today - timedelta(days=days_ago), "mood": mood, "feelings": feelings,
            })
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {len(ACTIVITIES)} activities, {len(ENTRIES)} sample entries"
        ))
