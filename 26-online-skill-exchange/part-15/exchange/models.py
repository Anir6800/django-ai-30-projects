from django.conf import settings
from django.db import models
from django.db.models import Q


class SkillQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Approved skills plus the user's own new skills."""
        if user.is_authenticated:
            return self.filter(Q(is_approved=True) | Q(owner=user))
        return self.filter(is_approved=True)


class Skill(models.Model):
    CATEGORIES = [
        ("language", "Languages"), ("art", "Music and art"), ("tech", "Technology"),
        ("life", "Home and life"), ("sport", "Sports and games"),
    ]
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="added_skills",
        help_text="Empty means a sample skill",
    )
    is_approved = models.BooleanField(default=False, help_text="Tick to show it to everyone")
    name = models.CharField(max_length=60, unique=True)
    category = models.CharField(max_length=20, choices=CATEGORIES)
    description = models.TextField(help_text="What will the learner be able to do?")
    first_session = models.CharField(
        max_length=200, blank=True,
        help_text="A simple plan for the first hour. Example: learn three chords",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    objects = SkillQuerySet.as_manager()

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Profile(models.Model):
    TIMES = [
        ("wd_morning", "Weekday mornings"), ("wd_evening", "Weekday evenings"),
        ("we_morning", "Weekend mornings"), ("we_evening", "Weekend evenings"),
    ]
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    name = models.CharField(max_length=80, help_text="Other students will see this name")
    about = models.TextField(max_length=300, blank=True)
    teaches = models.ManyToManyField(
        Skill, related_name="teachers", verbose_name="I can teach")
    learns = models.ManyToManyField(
        Skill, related_name="learners", verbose_name="I want to learn")
    free_times = models.JSONField(default=list)
    is_open = models.BooleanField("Show my profile to other students", default=False)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def time_names(self):
        return [label for key, label in self.TIMES if key in self.free_times]


class ExchangeRequest(models.Model):
    STATUSES = [("pending", "Waiting"), ("accepted", "Accepted"),
                ("declined", "Declined"), ("closed", "Closed")]

    sender = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="sent")
    receiver = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="received")
    sender_teaches = models.JSONField(default=list)
    receiver_teaches = models.JSONField(default=list)
    score = models.PositiveSmallIntegerField()
    status = models.CharField(max_length=10, choices=STATUSES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.sender} and {self.receiver}"


class Message(models.Model):
    exchange = models.ForeignKey(
        ExchangeRequest, on_delete=models.CASCADE, related_name="messages")
    author = models.ForeignKey(Profile, on_delete=models.CASCADE)
    text = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"Message {self.pk} from {self.author}"
