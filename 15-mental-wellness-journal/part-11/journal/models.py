from django.conf import settings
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


class EntryQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Users see only their own entries. Guests see only the invented samples."""
        if user.is_authenticated:
            return self.filter(owner=user)
        return self.filter(owner=None)


class Entry(models.Model):
    MOODS = [(1, "Very low"), (2, "Low"), (3, "Okay"), (4, "Good"), (5, "Very good")]
    FEELINGS = [
        ("calm", "Calm"), ("happy", "Happy"), ("thankful", "Thankful"), ("proud", "Proud"),
        ("tired", "Tired"), ("worried", "Worried"), ("sad", "Sad"), ("angry", "Angry"),
        ("lonely", "Lonely"),
    ]
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="entries",
        help_text="Empty means an invented sample entry",
    )
    date = models.DateField(default=timezone.localdate)
    mood = models.PositiveSmallIntegerField(choices=MOODS)
    feelings = models.JSONField(default=list, blank=True)
    text = models.TextField(max_length=5000)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = EntryQuerySet.as_manager()

    class Meta:
        ordering = ["-date", "-id"]
        verbose_name_plural = "entries"

    def __str__(self):
        return f"{self.date:%d %b %Y}: {self.get_mood_display()}"

    def feeling_names(self):
        return [label for key, label in self.FEELINGS if key in self.feelings]
