from django.conf import settings
from django.db import models
from django.db.models import Q


class ExerciseQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Everyone sees the samples. Users also see their own exercises."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Exercise(models.Model):
    MUSCLES = [
        ("legs", "Legs"), ("core", "Core"), ("upper", "Arms, chest and back"),
        ("cardio", "Heart and stamina"), ("stretch", "Stretching"),
    ]
    LEVELS = [(1, "Beginner"), (2, "Some experience"), (3, "Experienced")]
    EQUIPMENT = [
        ("none", "No equipment"), ("mat", "Mat"), ("band", "Resistance band"),
        ("dumbbell", "Dumbbells"),
    ]
    LIMITS = [("knee", "Knee"), ("back", "Back"), ("shoulder", "Shoulder"), ("wrist", "Wrist")]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="exercises",
        help_text="Empty means a sample exercise that everyone can see",
    )
    name = models.CharField(max_length=60)
    muscle = models.CharField(max_length=20, choices=MUSCLES)
    level = models.PositiveSmallIntegerField(choices=LEVELS, default=1)
    equipment = models.CharField(max_length=20, choices=EQUIPMENT, default="none")
    minutes = models.PositiveSmallIntegerField(default=4, help_text="Time with short breaks")
    low_impact = models.BooleanField("Low impact, no jumping", default=True)
    avoid_for = models.JSONField("Not good for a sore", default=list, blank=True)
    how_to = models.TextField("How to do it")

    objects = ExerciseQuerySet.as_manager()

    class Meta:
        ordering = ["name", "id"]

    def __str__(self):
        return self.name

    def limit_names(self):
        return [label for key, label in self.LIMITS if key in self.avoid_for]


class Profile(models.Model):
    GOALS = [
        ("general", "Feel fit in daily life"), ("strength", "Get stronger"),
        ("stamina", "Have more stamina"), ("flexibility", "Move more easily"),
    ]
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    goal = models.CharField(max_length=20, choices=GOALS, default="general")
    level = models.PositiveSmallIntegerField(choices=Exercise.LEVELS, default=1)
    days = models.PositiveSmallIntegerField("Days per week", default=3)
    minutes = models.PositiveSmallIntegerField("Minutes per day", default=20)
    equipment = models.JSONField(default=list, blank=True)
    limits = models.JSONField(default=list, blank=True)
    low_impact = models.BooleanField(default=True)

    def __str__(self):
        return f"Profile of {self.user}"

    def equipment_names(self):
        return [label for key, label in Exercise.EQUIPMENT if key in self.equipment]

    def limit_names(self):
        return [label for key, label in Exercise.LIMITS if key in self.limits]
