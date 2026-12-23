"""Finds free slots and books one without overlap."""
from collections import Counter
from datetime import datetime, time, timedelta

from django.db import transaction
from django.utils import timezone

from parking.models import Booking, ParkingArea, Vehicle

HOUR = timedelta(hours=1)


def overlaps(start1, end1, start2, end2):
    """10-12 and 11-13 overlap. 10-12 and 12-13 do not: the slot is free again at 12."""
    return start1 < end2 and start2 < end1


def this_hour():
    """The start of the current hour, for example 14:00 when it is 14:35."""
    return timezone.localtime().replace(minute=0, second=0, microsecond=0)


def make_start(date, hour):
    return timezone.make_aware(datetime.combine(date, time(hour)))


def active_bookings(area, start, end):
    """The overlap rule again, but now the database does the work."""
    return Booking.objects.filter(
        slot__area=area, cancelled=False, start__lt=end, end__gt=start)


def free_slots(area, start, end):
    taken = active_bookings(area, start, end).values("slot")
    return area.slots.exclude(pk__in=taken)


def book(user, area, vehicle, start, end, vehicle_number):
    """Books the first free slot, or returns None when the area is full."""
    with transaction.atomic():
        # A lock: the next booking for this area waits until we are finished.
        ParkingArea.objects.select_for_update().get(pk=area.pk)
        slot = free_slots(area, start, end).filter(vehicle=vehicle).first()
        if slot is None:
            return None
        hours = round((end - start) / HOUR)
        return Booking.objects.create(
            user=user, slot=slot, start=start, end=end,
            vehicle_number=vehicle_number, price=hours * area.price_per_hour,
        )


def free_by_hour(area, first, count=8):
    """How many car and bike slots are free in each of the next hours."""
    bookings = list(active_bookings(area, first, first + count * HOUR).select_related("slot"))
    rows = []
    for number in range(count):
        start = first + number * HOUR
        taken = Counter(b.slot.vehicle for b in bookings
                        if overlaps(b.start, b.end, start, start + HOUR))
        rows.append({"start": start, "car": area.car_slots - taken[Vehicle.CAR],
                     "bike": area.bike_slots - taken[Vehicle.BIKE]})
    return rows
