from django.db import models


class BloodGroup(models.TextChoices):
    O_NEG = "O-", "O-"
    O_POS = "O+", "O+"
    A_NEG = "A-", "A-"
    A_POS = "A+", "A+"
    B_NEG = "B-", "B-"
    B_POS = "B+", "B+"
    AB_NEG = "AB-", "AB-"
    AB_POS = "AB+", "AB+"


class Area(models.Model):
    """A part of a city. We save only its centre, never a home address."""
    name = models.CharField(max_length=60)
    city = models.CharField(max_length=60)
    lat = models.FloatField("latitude")
    lng = models.FloatField("longitude")

    class Meta:
        ordering = ["city", "name"]

    def __str__(self):
        return f"{self.name}, {self.city}"


class Donor(models.Model):
    GAPS = [(90, "90 days (men)"), (120, "120 days (women)")]

    name = models.CharField(max_length=80)
    blood_group = models.CharField(max_length=3, choices=BloodGroup.choices)
    area = models.ForeignKey(Area, on_delete=models.PROTECT, related_name="donors")
    phone = models.CharField(max_length=10, help_text="Hidden until you accept a request")
    last_donation = models.DateField(null=True, blank=True, help_text="Leave empty if never")
    gap_days = models.PositiveSmallIntegerField(
        "minimum gap between donations", choices=GAPS, default=90)
    available = models.BooleanField("I can donate now", default=True)
    consent = models.BooleanField(
        "Show my first name, blood group and area to other users", default=False)

    class Meta:
        ordering = ["blood_group", "name"]

    def __str__(self):
        return f"{self.short_name} ({self.blood_group})"

    @property
    def short_name(self):
        """Asha Patel becomes Asha P., so the full name stays private."""
        first, *rest = self.name.split()
        return f"{first} {rest[-1][0]}." if rest else first
