from django.conf import settings
from django.db import models
from django.db.models import Q

GENRES = [
    ("adventure", "Adventure"), ("mystery", "Mystery"), ("science", "Science fiction"),
    ("fantasy", "Fantasy"), ("horror", "Horror"), ("romance", "Romance"),
    ("family", "Family story"), ("humour", "Humour"), ("ideas", "Poetry and ideas"),
]
MOODS = [
    ("exciting", "Exciting"), ("dark", "Dark"), ("funny", "Funny"), ("warm", "Warm"),
    ("calm", "Calm"), ("thoughtful", "Thoughtful"), ("magical", "Magical"),
]


class BookQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample books (no owner) plus the user's own books."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Book(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="books",
        help_text="Empty means a sample book that everyone can see",
    )
    title = models.CharField(max_length=120)
    author = models.CharField(max_length=120, blank=True)
    genre = models.CharField(max_length=20, choices=GENRES, default="adventure")
    moods = models.CharField(
        max_length=100, blank=True, help_text="Separated by commas. Example: warm, funny",
    )
    year = models.PositiveSmallIntegerField(
        null=True, blank=True, help_text="First published. Leave empty if not known.",
    )
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = BookQuerySet.as_manager()

    class Meta:
        ordering = ["title", "id"]

    def __str__(self):
        return self.title

    def mood_list(self):
        return [mood.strip() for mood in self.moods.split(",") if mood.strip()]


class Reading(models.Model):
    """One book on one user's reading list."""
    STATUS = [("want", "Want to read"), ("reading", "Reading now"), ("finished", "Finished")]
    RATINGS = [(5, "5 - Loved it"), (4, "4 - Good"), (3, "3 - Okay"), (2, "2 - Weak"), (1, "1 - Bad")]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="readings"
    )
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="readings")
    status = models.CharField(max_length=10, choices=STATUS, default="want")
    rating = models.PositiveSmallIntegerField(choices=RATINGS, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["owner", "book"], name="one_row_per_book"),
        ]

    def __str__(self):
        return f"{self.book}: {self.get_status_display()}"


class Suggestion(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="suggestions"
    )
    moods = models.JSONField(default=list, blank=True)
    genre = models.CharField(max_length=20, choices=GENRES, blank=True)
    items = models.JSONField(default=list)
    note = models.TextField(blank=True)
    note_source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Suggestions of {self.created_at:%d %b %Y}"
