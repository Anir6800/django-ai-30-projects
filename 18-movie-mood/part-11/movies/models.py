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
