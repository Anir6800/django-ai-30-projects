from django.db import models


class Topic(models.Model):
    name = models.CharField(max_length=40, unique=True)
    hashtags = models.CharField(max_length=200, help_text="Example: #travel #trip")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


MOODS = [("happy", "Happy"), ("calm", "Calm"), ("funny", "Funny"), ("proud", "Proud")]


class Post(models.Model):
    title = models.CharField(max_length=80, help_text="Example: Sunset on the hill")
    topic = models.ForeignKey(Topic, on_delete=models.PROTECT)
    mood = models.CharField(max_length=10, choices=MOODS)
    caption = models.TextField(blank=True, max_length=300)
    hashtags = models.CharField(blank=True, max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title
