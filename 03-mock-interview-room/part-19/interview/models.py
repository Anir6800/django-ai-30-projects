from django.conf import settings
from django.db import models
from django.db.models import Q


class Role(models.Model):
    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class QuestionQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample questions (no owner) plus the user's own questions."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Question(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="questions",
        help_text="Empty means a sample question that everyone can see",
    )
    LEVELS = [("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")]

    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    level = models.CharField(max_length=10, choices=LEVELS, default="easy")
    text = models.CharField("question", max_length=250)
    key_points = models.TextField(
        help_text="Points a good answer has, separated by commas. "
                  "Use / for another name. Example: primary key/pk, unique",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    objects = QuestionQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.text


class Interview(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="interviews"
    )
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    score = models.PositiveSmallIntegerField(default=0)
    feedback = models.TextField(blank=True)
    feedback_source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.role} interview"


class Answer(models.Model):
    interview = models.ForeignKey(Interview, on_delete=models.CASCADE, related_name="answers")
    number = models.PositiveSmallIntegerField()
    # We copy the question, so editing it later does not change old interviews.
    question_text = models.CharField(max_length=250)
    key_points = models.TextField()
    text = models.TextField("your answer", blank=True)
    by_voice = models.BooleanField(default=False)
    answered = models.BooleanField(default=False)
    score = models.PositiveSmallIntegerField(default=0)
    found = models.JSONField(default=list)
    missed = models.JSONField(default=list)
    words = models.PositiveIntegerField(default=0)
    fillers = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["number"]

    def __str__(self):
        return f"{self.number}. {self.question_text}"
