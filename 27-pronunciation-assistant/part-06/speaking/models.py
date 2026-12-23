from django.db import models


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


class Phrase(models.Model):
    LEVELS = [("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")]

    language = models.ForeignKey(Language, on_delete=models.CASCADE)
    level = models.CharField(max_length=10, choices=LEVELS, default="easy")
    text = models.CharField("phrase", max_length=200)
    meaning = models.CharField(max_length=200, help_text="The meaning in simple English")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.text
