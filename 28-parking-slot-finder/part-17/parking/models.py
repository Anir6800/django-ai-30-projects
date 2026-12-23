from django.conf import settings
from django.db import models
from django.utils import timezone


class Vehicle(models.TextChoices):
    CAR = "car", "Car"
    BIKE = "bike", "Bike"


class ParkingArea(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="parking_areas",
        help_text="Empty means a made-up sample area",
    )
    name = models.CharField(max_length=80)
    address = models.CharField(max_length=120, help_text="Street or part of the city")
    lat = models.FloatField("latitude")
    lng = models.FloatField("longitude")
    price_per_hour = models.PositiveIntegerField("price per hour (Rs)")
    car_slots = models.PositiveSmallIntegerField("number of car slots", default=5)
    bike_slots = models.PositiveSmallIntegerField("number of bike slots", default=5)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def make_slots(self):
        """Adds the missing slots: C1, C2 ... for cars and B1, B2 ... for bikes."""
        plan = [(Vehicle.CAR, "C", self.car_slots), (Vehicle.BIKE, "B", self.bike_slots)]
        for vehicle, letter, total in plan:
            for number in range(1, total + 1):
                name = f"{letter}{number}"
                self.slots.get_or_create(name=name, defaults={"vehicle": vehicle})


class Slot(models.Model):
    """One marked place on the ground for one vehicle."""
    area = models.ForeignKey(ParkingArea, on_delete=models.CASCADE, related_name="slots")
    name = models.CharField(max_length=5)
    vehicle = models.CharField(max_length=4, choices=Vehicle.choices)

    class Meta:
        ordering = ["area", "id"]
        constraints = [
            models.UniqueConstraint(fields=["area", "name"], name="one_slot_name_per_area"),
        ]

    def __str__(self):
        return f"{self.name}, {self.area}"


class Booking(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="bookings", help_text="Empty means sample data",
    )
    slot = models.ForeignKey(Slot, on_delete=models.CASCADE, related_name="bookings")
    start = models.DateTimeField()
    end = models.DateTimeField()
    vehicle_number = models.CharField(max_length=12)
    price = models.PositiveIntegerField("price (Rs)")
    cancelled = models.BooleanField(default=False)

    class Meta:
        ordering = ["-start", "-id"]

    def __str__(self):
        return f"{self.slot} from {timezone.localtime(self.start):%d %b %Y, %H:%M}"

    @property
    def hours(self):
        return round((self.end - self.start).total_seconds() / 3600)

    @property
    def state(self):
        now = timezone.now()
        if self.cancelled:
            return "Cancelled"
        if now < self.start:
            return "Coming"
        return "Now" if now < self.end else "Finished"

    @property
    def can_cancel(self):
        """The slot is needed by others, so cancel before the time starts."""
        return self.state == "Coming"


class HourRecord(models.Model):
    """How full one area was during one hour in the past."""
    area = models.ForeignKey(ParkingArea, on_delete=models.CASCADE, related_name="records")
    date = models.DateField()
    hour = models.PositiveSmallIntegerField()
    percent = models.PositiveSmallIntegerField("percent full")

    class Meta:
        ordering = ["area", "date", "hour"]

    def __str__(self):
        return f"{self.area}, {self.date} {self.hour}:00, {self.percent}%"
