from django.conf import settings
from django.db import models
from django.db.models import Q


class SkillQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Approved skills plus the user's own new skills."""
        if user.is_authenticated:
            return self.filter(Q(is_approved=True) | Q(owner=user))
        return self.filter(is_approved=True)


class Skill(models.Model):
    CATEGORIES = [
        ("language", "Languages"), ("art", "Music and art"), ("tech", "Technology"),
        ("life", "Home and life"), ("sport", "Sports and games"),
    ]
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="added_skills",
        help_text="Empty means a sample skill",
    )
    is_approved = models.BooleanField(default=False, help_text="Tick to show it to everyone")
    name = models.CharField(max_length=60, unique=True)
    category = models.CharField(max_length=20, choices=CATEGORIES)
    description = models.TextField(help_text="What will the learner be able to do?")
    first_session = models.CharField(
        max_length=200, blank=True,
        help_text="A simple plan for the first hour. Example: learn three chords",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    objects = SkillQuerySet.as_manager()

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
