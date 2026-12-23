from django.db import models

INTENTS = [
    ("complaint", "Complaint"),
    ("meeting", "Meeting"),
    ("leave", "Leave request"),
    ("question", "Question"),
    ("thanks", "Thank you note"),
    ("other", "Other"),
]


class EmailTemplate(models.Model):
    name = models.CharField(max_length=80)
    intent = models.CharField(
        "for this kind of email", max_length=12, choices=INTENTS, default="other")
    body = models.TextField("main text")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["intent", "name"]

    def __str__(self):
        return self.name
