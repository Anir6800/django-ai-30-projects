from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Category(models.TextChoices):
    TUTOR = "tutor", "Tutor"
    ELECTRICIAN = "electrician", "Electrician"
    PLUMBER = "plumber", "Plumber"
    DESIGNER = "designer", "Designer"
    MOBILE = "mobile", "Mobile repair"
    COMPUTER = "computer", "Computer repair"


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


class Provider(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="providers",
        help_text="Empty means a made-up sample provider",
    )
    name = models.CharField("name or shop name", max_length=80)
    category = models.CharField(max_length=20, choices=Category.choices)
    area = models.ForeignKey(Area, on_delete=models.PROTECT, related_name="providers")
    rate = models.PositiveIntegerField("price per hour (Rs)")
    experience = models.PositiveSmallIntegerField("years of experience", default=1)
    about = models.TextField(help_text="What work do you do?")
    phone = models.CharField(max_length=10, help_text="Hidden until you accept a booking")

    class Meta:
        ordering = ["category", "name"]

    def __str__(self):
        return self.name

    def star_list(self):
        return [review.stars for review in self.reviews.all()]

    def average_stars(self):
        stars = self.star_list()
        return round(sum(stars) / len(stars), 1) if stars else None


class Review(models.Model):
    provider = models.ForeignKey(Provider, on_delete=models.CASCADE, related_name="reviews")
    stars = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.CharField(max_length=200, blank=True)
    is_sample = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.stars} stars for {self.provider}"
