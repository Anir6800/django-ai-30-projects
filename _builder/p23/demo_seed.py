import sys
from datetime import timedelta
from pathlib import Path

from django.contrib.auth.models import User
from django.utils import timezone

from services_app.models import Area, Booking, Provider, Review
from services_app.services.ai import write_request

user = User.objects.create_user("demo", password="demo-pass-123")
friend = User.objects.create_user("sample_friend")  # no password, so nobody can log in
today = timezone.localdate()
mine = Provider.objects.create(owner=user, name="Demo Web Design", category="designer", area=Area.objects.get(name="Vastrapur"),
                               rate=450, experience=2, about="Simple websites and posters for small shops.", phone="0000000098")


def book(customer, provider, days, hour, status, problem):
    text, _ = write_request(provider.get_category_display(), problem)
    return Booking.objects.create(customer=customer, provider=provider, date=today + timedelta(days=days), hour=hour, status=status, message=text)


P = lambda name: Provider.objects.get(name=name)
done = book(user, P("Bright Spark Electric"), -9, 10, "completed", "The ceiling fan makes noise and is slow")
Review.objects.create(booking=done, provider=done.provider, stars=5, comment="Came on time and fixed the fan in 30 minutes.")
done = book(user, P("Quick Tap Repairs"), -4, 16, "completed", "The kitchen tap is leaking")
Review.objects.create(booking=done, provider=done.provider, stars=4, comment="Good work, clean and quick.")
book(user, P("Fast Byte Repairs"), 0, 12, "accepted", "My laptop is very slow and needs a check")
book(user, P("Python with Neha"), 3, 18, "accepted", "Help with a small Python college project")
book(user, P("Screen Fix Point"), -2, 11, "cancelled", "The phone screen is broken")
book(friend, mine, 2, 11, "requested", "A poster for our college tech event")

sys.path.insert(0, str(Path("../../_builder/p23").resolve()))
from kit import fresh_dates
fresh_dates(["services_app.Booking.date"])
