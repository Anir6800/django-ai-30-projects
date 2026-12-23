from django.conf import settings
from django.db import models
from django.db.models import Q

from .services.diff import compare_words


TONES = [
    ("formal", "Formal (teacher, office)"),
    ("friendly", "Friendly (friend, classmate)"),
    ("simple", "Simple (short, easy words)"),
]


class DraftQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample drafts (no owner) plus the user's own drafts."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Draft(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="drafts",
        help_text="Empty means a sample that everyone can see",
    )
    title = models.CharField(max_length=120)
    text = models.TextField("your text")
    tone = models.CharField(
        "tone you want", max_length=10, choices=TONES, default="formal")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = DraftQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title


class Rewrite(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="rewrites"
    )
    draft = models.ForeignKey(Draft, on_delete=models.CASCADE)
    tone = models.CharField(max_length=10, choices=TONES)
    original = models.TextField()  # a copy, so the colours stay correct after an edit
    text = models.TextField()
    changes = models.JSONField(default=list)
    source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.draft.title} ({self.tone})"

    @property
    def pieces(self):
        return compare_words(self.original, self.text)
