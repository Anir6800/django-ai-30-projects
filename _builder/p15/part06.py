from kit import RUN, HOST
from text import K

def code(o):
    o.write("journal/admin.py", '''
from django.contrib import admin

from .models import Activity, Entry


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ["title", "minutes", "lowest_mood", "highest_mood"]
    search_fields = ["title", "steps"]


@admin.register(Entry)
class EntryAdmin(admin.ModelAdmin):
    list_display = ["date", "mood"]
    list_filter = ["mood"]
''')
    o.write("journal/management/__init__.py", "")
    o.write("journal/management/commands/__init__.py", "")
    o.write(K.SEED, '''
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
            Entry.objects.update_or_create(text=text, defaults={
                "date": today - timedelta(days=days_ago), "mood": mood, "feelings": feelings,
            })
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {len(ACTIVITIES)} activities, {len(ENTRIES)} sample entries"
        ))
''')

LESSON = dict(
    title="Admin panel and sample data",
    goal="Manage your data in Django's admin panel and fill the database with one command.",
    outcomes=["Create an admin user", "Register models in the admin", "Write a command with dates that are always fresh"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("timedelta", "A length of time. Today minus 3 days gives the date three days ago.")],
    code=[("journal/admin.py", "@admin.register(Activity)", 4, "Show activities in the admin", ["`list_display` chooses the columns.", "`search_fields` adds a search box."]),
          (K.SEED, "today = timezone", 5, "Entries with fresh dates", ["The dates are counted back from today.", "`update_or_create` changes the old row and adds no copy."])],
    run=RUN[:3] + ["python manage.py createsuperuser", RUN[3]],
    open=f"{HOST}/admin/",
    build=["Register both models in `journal/admin.py`.", "Create the folders `journal/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py`.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 10 activities, 8 sample entries`", "Activities and Entries are listed in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Models are missing in the admin", "Register them in `admin.py` and restart the server.")],
    task=["Register Activity and Entry in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds activities and invented entries.", "Add one more safe activity from the admin panel."],
    done=["You can search activities in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add 3 more activities. Keep them short, free and safe for everyone.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does update_or_create do?", "It changes the row if it exists; otherwise it creates it."),
          ("Why do we count dates back from today?", "So the sample data never looks old.")])
