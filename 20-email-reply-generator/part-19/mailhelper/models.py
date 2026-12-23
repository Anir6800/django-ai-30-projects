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


class ReceivedEmail(models.Model):
    """An email that the user got and pasted here, with the wishes for the reply."""
    TONES = [("formal", "Formal"), ("friendly", "Friendly"), ("sorry", "Sorry (for a mistake)")]
    LENGTHS = [("short", "Short"), ("normal", "Normal")]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_emails"
    )
    sender_name = models.CharField("who wrote to you?", max_length=60)
    subject = models.CharField(max_length=150)
    body = models.TextField("their email")
    key_points = models.TextField("your answer, one point on each line")
    tone = models.CharField(
        "tone of the reply", max_length=10, choices=TONES, default="formal")
    length = models.CharField(
        "length of the reply", max_length=10, choices=LENGTHS, default="normal")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.subject


class Reply(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="replies"
    )
    email = models.ForeignKey(ReceivedEmail, on_delete=models.CASCADE)
    subject = models.CharField(max_length=160)
    text = models.TextField("reply")
    intent = models.CharField(max_length=12, choices=INTENTS)
    words = models.JSONField(default=list)
    template_name = models.CharField(max_length=80)
    source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.subject
