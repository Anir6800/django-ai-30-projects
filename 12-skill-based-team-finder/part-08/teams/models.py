from django.db import models


class Skill(models.Model):
    name = models.CharField(max_length=60, unique=True)
    category = models.CharField(max_length=60, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class ProjectIdea(models.Model):
    TOPICS = [
        ("web", "Web"), ("mobile", "Mobile apps"), ("ai", "AI and data"),
        ("games", "Games"), ("health", "Health"), ("education", "Education"),
        ("green", "Environment"),
    ]
    title = models.CharField(max_length=120)
    topic = models.CharField(max_length=20, choices=TOPICS)
    summary = models.TextField(help_text="What will you build, and who will use it?")
    skills = models.ManyToManyField(
        Skill, related_name="ideas", verbose_name="Skills needed")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title
