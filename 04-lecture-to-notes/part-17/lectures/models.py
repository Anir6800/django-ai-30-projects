from django.conf import settings
from django.db import models
from django.db.models import Q


class Subject(models.Model):
    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class LectureQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample lectures (no owner) plus the user's own lectures."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Lecture(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="lectures",
        help_text="Empty means a sample lecture that everyone can see",
    )
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    title = models.CharField(max_length=120)
    transcript = models.TextField(blank=True, help_text="The words of the lecture as text")
    audio = models.FileField(upload_to="audio/", blank=True, help_text="MP3 or WAV, up to 14 MB")
    transcript_source = models.CharField(max_length=10, default="typed", editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = LectureQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title


class NoteSet(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notes"
    )
    lecture = models.ForeignKey(Lecture, on_delete=models.CASCADE)
    summary = models.JSONField(default=list)
    sections = models.JSONField(default=list)
    questions = models.JSONField(default=list)
    source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Notes: {self.lecture.title}"


class QuizResult(models.Model):
    notes = models.ForeignKey(NoteSet, on_delete=models.CASCADE, related_name="results")
    answers = models.JSONField(default=list)
    score = models.PositiveSmallIntegerField(help_text="Percent")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.notes}: {self.score}%"
