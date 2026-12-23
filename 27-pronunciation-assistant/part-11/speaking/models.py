from django.conf import settings
from django.db import models
from django.db.models import Q


class Language(models.Model):
    name = models.CharField(max_length=60, unique=True)
    code = models.CharField(
        max_length=10, default="en-IN",
        help_text="The browser uses this code. Example: en-IN, hi-IN, fr-FR",
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class PhraseQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample phrases (no owner) plus the user's own phrases."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Phrase(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="phrases",
        help_text="Empty means a sample phrase that everyone can see",
    )
    LEVELS = [("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")]

    language = models.ForeignKey(Language, on_delete=models.CASCADE)
    level = models.CharField(max_length=10, choices=LEVELS, default="easy")
    text = models.CharField("phrase", max_length=200)
    meaning = models.CharField(max_length=200, help_text="The meaning in simple English")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = PhraseQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.text
