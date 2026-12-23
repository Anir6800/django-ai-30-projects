import sys
from datetime import datetime, time, timedelta
from pathlib import Path

from django.contrib.auth.models import User
from django.utils import timezone

from pets.models import CareLog, Pet, Reminder

user = User.objects.create_user("demo", "demo@example.com", "demo-pass-123")
today = timezone.localdate()


def at(days, hour):
    return timezone.make_aware(datetime.combine(today + timedelta(days=days), time(hour)))


tiger = Pet.objects.create(owner=user, name="Tiger", species="dog", breed="Beagle", birth_date=today - timedelta(days=830), weight="11.40", notes="Likes carrots. Pulls on the leash.")
mimi = Pet.objects.create(owner=user, name="Mimi", species="cat", breed="Persian", birth_date=today - timedelta(days=410), weight="3.60", notes="Needs brushing often.")

for pet, kind, title, days, hour, repeat in [
    (tiger, "vet", "Yearly health check", -1, 11, "yearly"), (tiger, "food", "Evening meal", 0, 23, "daily"),
    (tiger, "walk", "Morning walk", 1, 7, "daily"), (tiger, "vaccine", "Rabies vaccine", 18, 11, "yearly"),
    (mimi, "cleaning", "Change the litter", 1, 8, "daily"), (mimi, "bath", "Brush the long coat", 3, 18, "weekly"),
    (mimi, "vaccine", "Booster vaccine", 40, 12, "none"),
]:
    Reminder.objects.create(pet=pet, kind=kind, title=title, due_at=at(days, hour), repeat=repeat)

for days in range(1, 14):
    if days not in (4, 9):
        CareLog.objects.create(pet=tiger, kind="food", title="Evening meal", done_at=at(-days, 20))
    if days % 3:
        CareLog.objects.create(pet=tiger, kind="walk", title="Morning walk", done_at=at(-days, 7))
    if days != 6:
        CareLog.objects.create(pet=mimi, kind="cleaning", title="Change the litter", done_at=at(-days, 8))
    if days in (4, 11):
        CareLog.objects.create(pet=mimi, kind="bath", title="Brush the long coat", done_at=at(-days, 18))

sys.path.insert(0, str(Path("../../_builder/p24").resolve()))
from kit import fresh_dates
fresh_dates(["pets.Reminder.due_at", "pets.Reminder.start_at", "pets.CareLog.done_at", "pets.Pet.birth_date"])
