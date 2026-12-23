from django.conf import settings
from django.db import models
from django.db.models import Q


class Skill(models.Model):
    name = models.CharField(max_length=60, unique=True)
    category = models.CharField(max_length=60, blank=True)
    aliases = models.CharField(
        max_length=200, blank=True,
        help_text="Other names, separated by commas. Example: js, es6",
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class JobQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample jobs (no owner) plus the user's own jobs."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class JobDescription(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="jobs",
        help_text="Empty means a sample job that everyone can see",
    )
    title = models.CharField(max_length=120)
    company = models.CharField(max_length=120, blank=True)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    objects = JobQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.title} at {self.company}" if self.company else self.title
