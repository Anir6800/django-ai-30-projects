from django.conf import settings
from django.db import models
from django.db.models import Q


class SnippetQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample snippets (no owner) plus the user's own snippets."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Snippet(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="snippets",
        help_text="Empty means a sample that everyone can see",
    )
    title = models.CharField(max_length=120)
    goal = models.CharField(
        "what should it do?", max_length=200, blank=True,
        help_text="Optional. Example: find the average of three marks",
    )
    code = models.TextField("Python code")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = SnippetQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title
