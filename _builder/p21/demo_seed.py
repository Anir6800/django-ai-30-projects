import sys
from datetime import timedelta
from pathlib import Path

from django.contrib.auth.models import User
from django.utils import timezone

from donors.models import Area, ContactRequest, Donor, Need
from donors.services.ai import get_message
from donors.services.contact import ask_donor, matches_for

user = User.objects.create_user("demo", password="demo-pass-123")
friend = User.objects.create_user("sample_friend")  # no password, so nobody can log in
today = timezone.localdate()
mine = Donor.objects.create(owner=user, name="Demo User", blood_group="O+", phone="0000000098", consent=True,
                            area=Area.objects.get(name="Vastrapur"), last_donation=today - timedelta(days=160))
helper = Donor.objects.create(owner=friend, name="Hetal Sample", blood_group="B+", phone="0000000099", consent=True,
                              area=Area.objects.get(name="Navrangpura"))
for group, hospital, lat, lng, days, count in [
    ("O+", "Sample City Hospital", 23.0520, 72.6030, 6, 2),
    ("AB-", "Sample Heart Clinic", 23.0300, 72.5400, 4, 1),
    ("B+", "Sample City Hospital", 23.0520, 72.6030, 2, 3),
]:
    need = Need(owner=user, blood_group=group, hospital=hospital, lat=lat, lng=lng, needed_by=today + timedelta(days=days))
    need.message, need.message_source = get_message(need)
    need.save()
    for match in matches_for(need)[:count]:
        ask_donor(need, match["donor"])
need = Need(owner=friend, blood_group="A+", hospital="Sample Care Hospital", lat=23.04, lng=72.53, needed_by=today + timedelta(days=3))
need.message, need.message_source = get_message(need)
need.save()
ask_donor(need, mine)

sys.path.insert(0, str(Path("../../_builder/p21").resolve()))
from kit import fresh_dates
fresh_dates(["donors.Donor.last_donation", "donors.Need.needed_by"])
