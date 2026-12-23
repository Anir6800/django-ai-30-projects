from django.conf import settings
from django.db import models
from django.db.models import Q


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
