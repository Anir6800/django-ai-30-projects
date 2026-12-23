from django.db import models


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

    name = models.CharField(max_length=60)
    muscle = models.CharField(max_length=20, choices=MUSCLES)
    level = models.PositiveSmallIntegerField(choices=LEVELS, default=1)
    equipment = models.CharField(max_length=20, choices=EQUIPMENT, default="none")
    minutes = models.PositiveSmallIntegerField(default=4, help_text="Time with short breaks")
    low_impact = models.BooleanField("Low impact, no jumping", default=True)
    avoid_for = models.JSONField("Not good for a sore", default=list, blank=True)
    how_to = models.TextField("How to do it")

    class Meta:
        ordering = ["name", "id"]

    def __str__(self):
        return self.name

    def limit_names(self):
        return [label for key, label in self.LIMITS if key in self.avoid_for]
