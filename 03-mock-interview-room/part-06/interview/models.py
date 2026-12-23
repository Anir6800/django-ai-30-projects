from django.db import models


class Role(models.Model):
    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Question(models.Model):
    LEVELS = [("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")]

    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    level = models.CharField(max_length=10, choices=LEVELS, default="easy")
    text = models.CharField("question", max_length=250)
    key_points = models.TextField(
        help_text="Points a good answer has, separated by commas. "
                  "Use / for another name. Example: primary key/pk, unique",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.text
