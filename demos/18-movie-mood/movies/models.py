from django.core.validators import MaxValueValidator, MinValueValidator
from django.conf import settings
from django.db import models
from django.db.models import Q

GENRES = [
    ("action", "Action"), ("adventure", "Adventure"), ("animation", "Animation"),
    ("comedy", "Comedy"), ("drama", "Drama"), ("family", "Family"), ("horror", "Horror"),
    ("music", "Music"), ("mystery", "Mystery"), ("romance", "Romance"),
    ("science", "Science fiction"),
]
MOODS = [
    ("funny", "Funny"), ("exciting", "Exciting"), ("relaxing", "Relaxing"),
    ("emotional", "Emotional"), ("inspiring", "Inspiring"), ("romantic", "Romantic"),
    ("scary", "Scary"), ("thoughtful", "Thoughtful"),
]
LANGUAGES = [
    ("hi", "Hindi"), ("en", "English"), ("ta", "Tamil"), ("te", "Telugu"),
    ("ml", "Malayalam"), ("bn", "Bengali"),
]


class MovieQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample films (no owner) plus the user's own films."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Movie(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="movies",
        help_text="Empty means a sample movie that everyone can see",
    )
    title = models.CharField(max_length=120)
    genre = models.CharField(max_length=20, choices=GENRES, default="comedy")
    moods = models.CharField(
        max_length=100, blank=True, help_text="Separated by commas. Example: funny, relaxing",
    )
    language = models.CharField(max_length=2, choices=LANGUAGES, default="hi")
    minutes = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(400)],
        help_text="Length of the film",
    )
    year = models.PositiveSmallIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1888), MaxValueValidator(2100)],
    )
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = MovieQuerySet.as_manager()

    class Meta:
        ordering = ["title", "id"]

    def __str__(self):
        return self.title

    def mood_list(self):
        return [mood.strip() for mood in self.moods.split(",") if mood.strip()]


class WatchItem(models.Model):
    """One film on one user's watchlist."""
    STATUS = [("want", "Want to watch"), ("watched", "Watched")]
    RATINGS = [(5, "5 - Loved it"), (4, "4 - Good"), (3, "3 - Okay"), (2, "2 - Weak"), (1, "1 - Bad")]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="watchlist"
    )
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="watch_items")
    status = models.CharField(max_length=10, choices=STATUS, default="want")
    rating = models.PositiveSmallIntegerField(choices=RATINGS, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["owner", "movie"], name="one_row_per_movie"),
        ]

    def __str__(self):
        return f"{self.movie}: {self.get_status_display()}"


class Pick(models.Model):
    """The wishes of a user and the films that the app found."""
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="picks"
    )
    moods = models.JSONField(default=list, blank=True)
    genre = models.CharField(max_length=20, choices=GENRES, blank=True)
    language = models.CharField(max_length=2, choices=LANGUAGES, blank=True)
    max_minutes = models.PositiveSmallIntegerField(null=True, blank=True)
    items = models.JSONField(default=list)
    source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Films of {self.created_at:%d %b %Y}"


class ChatMessage(models.Model):
    """One question to the AI chat and its answer."""
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="chat_messages"
    )
    question = models.TextField(blank=True)
    answer = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]

    def __str__(self):
        return f"Chat message {self.pk}"
