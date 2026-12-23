from django.conf import settings
from django.db import models
from django.db.models import Q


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


class DonorQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Available donors who agreed to be listed, plus the user's own profile."""
        return self.filter(Q(consent=True, available=True) | Q(owner=user))


class Donor(models.Model):
    GAPS = [(90, "90 days (men)"), (120, "120 days (women)")]

    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="donor",
        help_text="Empty means a made-up sample donor",
    )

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

    objects = DonorQuerySet.as_manager()

    class Meta:
        ordering = ["blood_group", "name"]

    def __str__(self):
        return f"{self.short_name} ({self.blood_group})"

    @property
    def short_name(self):
        """Asha Patel becomes Asha P., so the full name stays private."""
        first, *rest = self.name.split()
        return f"{first} {rest[-1][0]}." if rest else first


class Need(models.Model):
    """Blood needed for a patient at a hospital."""
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="needs"
    )
    blood_group = models.CharField("patient's blood group", max_length=3, choices=BloodGroup.choices)
    units = models.PositiveSmallIntegerField(default=1, help_text="1 unit is one bag of blood")
    hospital = models.CharField(max_length=100)
    lat = models.FloatField("hospital latitude")
    lng = models.FloatField("hospital longitude")
    needed_by = models.DateField()
    message = models.TextField(blank=True)
    message_source = models.CharField(max_length=10, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.blood_group} blood at {self.hospital}"


class ContactRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Waiting for an answer"
        ACCEPTED = "accepted", "Accepted"
        DECLINED = "declined", "Declined"

    need = models.ForeignKey(Need, on_delete=models.CASCADE, related_name="requests")
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE, related_name="requests")
    message = models.TextField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["need", "donor"], name="ask_a_donor_only_once"),
        ]

    def __str__(self):
        return f"Request to {self.donor}"

    @property
    def phone(self):
        """The number is visible only after the donor says yes."""
        return self.donor.phone if self.status == self.Status.ACCEPTED else ""
