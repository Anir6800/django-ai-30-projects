from django.db import models


class Draft(models.Model):
    title = models.CharField(max_length=120)
    text = models.TextField("your text")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title
