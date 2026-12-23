import sys
from datetime import time, timedelta
from pathlib import Path

from django.contrib.auth.models import User
from django.utils import timezone

from travel.models import Place, Trip
from travel.services.maps import city_center
from travel.services.planning import save_plan

user = User.objects.create_user("demo", password="demo-pass-123")
today = timezone.localdate()
for city, days, start, end, budget, interests in [
    ("Ahmedabad", 12, 9, 18, 600, ["history", "faith"]),
    ("Mumbai", 9, 8, 20, 1200, ["history", "museum", "nature"]),
    ("Jaipur", 5, 10, 17, 500, ["history", "shopping"]),
    ("Ahmedabad", 3, 14, 23, 800, ["nature", "food", "shopping"]),
    ("Jaipur", 2, 9, 20, 1500, ["history", "museum", "nature", "shopping"]),
]:
    lat, lng = city_center(list(Place.objects.filter(city=city)))
    save_plan(Trip.objects.create(
        owner=user, city=city, date=today + timedelta(days=days), start_time=time(start), end_time=time(end),
        budget=budget, interests=interests, start_lat=round(lat, 4), start_lng=round(lng, 4)))

sys.path.insert(0, str(Path("../../_builder/p08").resolve()))
from kit import fresh_dates
fresh_dates(["travel.Trip.date"])
