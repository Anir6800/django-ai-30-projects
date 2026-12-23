from django.conf import settings
from django.db import models
from django.db.models import Q

INTENTS = [
    ("complaint", "Complaint"),
    ("meeting", "Meeting"),
    ("leave", "Leave request"),
    ("question", "Question"),
    ("thanks", "Thank you note"),
    ("other", "Other"),
]


class TemplateQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample email templates (no owner) plus the user's own email templates."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class EmailTemplate(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="email_templates",
        help_text="Empty means a sample that everyone can see",
    )
    name = models.CharField(max_length=80)
    intent = models.CharField(
        "for this kind of email", max_length=12, choices=INTENTS, default="other")
    body = models.TextField("main text")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = TemplateQuerySet.as_manager()

    class Meta:
        ordering = ["intent", "name"]

    def __str__(self):
        return self.name
