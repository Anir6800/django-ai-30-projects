from django.db import models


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


class JobDescription(models.Model):
    title = models.CharField(max_length=120)
    company = models.CharField(max_length=120, blank=True)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.title} at {self.company}" if self.company else self.title
