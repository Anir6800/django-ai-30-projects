from django.db import models


class Skill(models.Model):
    CATEGORIES = [
        ("language", "Languages"), ("art", "Music and art"), ("tech", "Technology"),
        ("life", "Home and life"), ("sport", "Sports and games"),
    ]
    name = models.CharField(max_length=60, unique=True)
    category = models.CharField(max_length=20, choices=CATEGORIES)
    description = models.TextField(help_text="What will the learner be able to do?")
    first_session = models.CharField(
        max_length=200, blank=True,
        help_text="A simple plan for the first hour. Example: learn three chords",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
