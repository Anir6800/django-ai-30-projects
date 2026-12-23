import sys
from datetime import timedelta
from pathlib import Path

from django.contrib.auth.models import User
from django.utils import timezone

from parking.models import ParkingArea
from parking.services.availability import book, make_start

user = User.objects.create_user("demo", password="demo-pass-123")
friend = User.objects.create_user("sample_friend")  # no password, so nobody can log in
today = timezone.localdate()
mine = ParkingArea.objects.create(owner=user, name="Demo Corner Parking", address="Paldi", lat=23.0120, lng=72.5630,
                                  price_per_hour=15, car_slots=3, bike_slots=4)
mine.make_slots()


def save(who, area, vehicle, days, hour, hours, number, cancelled=False):
    start = make_start(today + timedelta(days=days), hour)
    booking = book(who, area, vehicle, start, start + timedelta(hours=hours), number)
    assert booking, f"{area} is full"
    booking.cancelled = cancelled
    booking.save()


A = lambda name: ParkingArea.objects.get(name=name)
save(user, A("City Mall Parking"), "car", -12, 17, 3, "GJ01XX0001")
save(user, A("Station Parking"), "car", -8, 9, 8, "GJ01XX0001")
save(user, A("Riverside Parking"), "bike", -5, 18, 2, "GJ01XX0002")
save(user, A("Lake Garden Parking"), "bike", 1, 18, 2, "GJ01XX0002")
save(user, A("University Gate Parking"), "bike", 2, 10, 4, "GJ01XX0002")
save(user, A("Tech Park Parking"), "bike", 3, 9, 1, "GJ01XX0002", cancelled=True)
save(friend, mine, "car", 0, 10, 12, "GJ01XX0003")
save(friend, mine, "bike", 0, 9, 12, "GJ01XX0004")

sys.path.insert(0, str(Path("../../_builder/p28").resolve()))
from kit import fresh_dates
# The past hours keep their dates: the prediction needs the correct weekday for each record.
fresh_dates(["parking.Booking.start", "parking.Booking.end"])
