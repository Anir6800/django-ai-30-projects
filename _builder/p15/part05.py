from kit import RUN
from text import K

def code(o):
    o.write(K.M, '''
from django.db import models
from django.utils import timezone


class Activity(models.Model):
    """A small, safe thing to do. Everybody sees the same list."""
    title = models.CharField(max_length=80, unique=True)
    steps = models.TextField(help_text="How to do it, in simple words")
    minutes = models.PositiveSmallIntegerField(default=5)
    lowest_mood = models.PositiveSmallIntegerField(default=1)
    highest_mood = models.PositiveSmallIntegerField(default=5)

    class Meta:
        ordering = ["minutes", "title"]
        verbose_name_plural = "activities"

    def __str__(self):
        return self.title


class Entry(models.Model):
    MOODS = [(1, "Very low"), (2, "Low"), (3, "Okay"), (4, "Good"), (5, "Very good")]
    FEELINGS = [
        ("calm", "Calm"), ("happy", "Happy"), ("thankful", "Thankful"), ("proud", "Proud"),
        ("tired", "Tired"), ("worried", "Worried"), ("sad", "Sad"), ("angry", "Angry"),
        ("lonely", "Lonely"),
    ]
    date = models.DateField(default=timezone.localdate)
    mood = models.PositiveSmallIntegerField(choices=MOODS)
    feelings = models.JSONField(default=list, blank=True)
    text = models.TextField(max_length=5000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-id"]
        verbose_name_plural = "entries"

    def __str__(self):
        return f"{self.date:%d %b %Y}: {self.get_mood_display()}"

    def feeling_names(self):
        return [label for key, label in self.FEELINGS if key in self.feelings]
''')
    o.run("manage.py", "makemigrations", "journal")

LESSON = dict(
    title="Models and migrations",
    goal="Create database tables for journal entries and for small, safe activities.",
    outcomes=["Write a Django model", "Use choices for the five moods", "Create and apply migrations"],
    analogy="A model is like the printed lines in a diary. The lines decide where the date, the mood and the text go. Each saved object is one new page.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("Choices", "A fixed list of allowed values. Mood is a number from 1 to 5 with a name."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("journal/models.py", "date = models", 5, "What one entry keeps", ["Today's date is filled in automatically.", "`JSONField` keeps a list of feelings.", "The text can have up to 5000 letters."]),
          ("journal/models.py", "title = models", 5, "The Activity table", ["`unique=True` stops two activities with the same title.", "Lowest and highest mood say when an activity fits."])],
    run=RUN[:2] + ["python manage.py shell"],
    build=["Write both classes in `journal/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Activity.objects.create(title=\"Slow walk\")`.", "Type `Activity.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying journal.0001_initial... OK`", "The shell shows `<QuerySet [<Activity: Slow walk>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: journal_activity`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `journal` is in `INSTALLED_APPS` and the file is saved."),
              ("`UNIQUE constraint failed`", "An activity with that title already exists.")],
    task=["Create an Activity model with title, steps, minutes and a mood range.", "Create an Entry model with date, mood, feelings and text.", "Make and apply the migrations.", "Add three activities using the Django shell."],
    done=["The migration file exists", "Activity.objects.count() returns 3"],
    extra="In the shell, find all activities of 5 minutes or less with minutes__lte=5.",
    quiz=[("What does one model class become?", "One database table."),
          ("Why do we save the mood as a number?", "Then we can calculate an average later."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database.")])
