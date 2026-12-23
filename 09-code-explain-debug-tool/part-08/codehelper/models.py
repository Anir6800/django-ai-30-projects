from django.db import models


class Snippet(models.Model):
    title = models.CharField(max_length=120)
    goal = models.CharField(
        "what should it do?", max_length=200, blank=True,
        help_text="Optional. Example: find the average of three marks",
    )
    code = models.TextField("Python code")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title
