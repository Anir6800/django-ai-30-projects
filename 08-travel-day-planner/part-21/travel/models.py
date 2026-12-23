from datetime import time

from django.conf import settings
from django.db import models
from django.db.models import Q


class Interest(models.TextChoices):
    HISTORY = "history", "History"
    NATURE = "nature", "Nature and views"
    FOOD = "food", "Food"
    SHOPPING = "shopping", "Shopping"
    MUSEUM = "museum", "Art and museums"
    FAITH = "faith", "Religious places"


class PlaceQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample places (no owner) plus the user's own places."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Place(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="places",
        help_text="Empty means a sample place that everyone can see",
    )
    name = models.CharField(max_length=80)
    city = models.CharField(max_length=60)
    interest = models.CharField(
        max_length=20, choices=Interest.choices, default=Interest.HISTORY)
    lat = models.FloatField("latitude", help_text="Example: 23.0225")
    lng = models.FloatField("longitude", help_text="Example: 72.5714")
    ticket = models.PositiveIntegerField("ticket price (Rs)", default=0)
    visit_minutes = models.PositiveIntegerField("visit time (minutes)", default=60)
    opens = models.TimeField(default=time(9, 0), help_text="Example: 09:00")
    closes = models.TimeField(default=time(18, 0), help_text="Example: 18:00")
    about = models.TextField(blank=True)

    objects = PlaceQuerySet.as_manager()

    class Meta:
        ordering = ["city", "name"]

    def __str__(self):
        return f"{self.name}, {self.city}"


class Trip(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="trips"
    )
    city = models.CharField(max_length=60)
    date = models.DateField()
    start_time = models.TimeField(default=time(9, 0))
    end_time = models.TimeField(default=time(18, 0))
    budget = models.PositiveIntegerField("budget for tickets and travel (Rs)", default=1000)
    interests = models.JSONField(default=list)
    start_lat = models.FloatField("start latitude")
    start_lng = models.FloatField("start longitude")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.city} on {self.date:%d %b %Y}"

    def places(self):
        """Places in this city that match the chosen interests."""
        in_city = Place.objects.visible_to(self.owner).filter(city=self.city)
        return in_city.filter(interest__in=self.interests)


class Plan(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name="plans")
    stops = models.JSONField(default=list)
    skipped = models.JSONField(default=list)
    total_cost = models.PositiveIntegerField(default=0)
    total_km = models.FloatField(default=0)
    tips = models.TextField(blank=True)
    source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Plan for {self.trip}"


class ChatMessage(models.Model):
    """One question to the AI chat and its answer."""
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="chat_messages"
    )
    question = models.TextField(blank=True)
    answer = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]

    def __str__(self):
        return f"Chat message {self.pk}"
