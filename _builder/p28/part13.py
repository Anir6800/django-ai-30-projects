import kit
from text import k

def code(o):
    o = k.ops(o)
    M, V, F, S, N = "parking/models.py", "parking/views.py", "parking/forms.py", "parking/management/commands/seed_demo.py", "parking/services/nearby.py"
    o.append(M, '''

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

    class Meta:
        ordering = ["-start", "-id"]

    def __str__(self):
        return f"{self.slot} from {timezone.localtime(self.start):%d %b %Y, %H:%M}"

    @property
    def hours(self):
        return round((self.end - self.start).total_seconds() / 3600)
''')
    o.replace(M, "from django.db import models\n", "from django.db import models\nfrom django.utils import timezone\n")
    o.migration("booking")
    o.write("parking/services/availability.py", '''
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
    return timezone.now().replace(minute=0, second=0, microsecond=0) - half_hour_shift()


def make_start(date, hour):
    return timezone.make_aware(datetime.combine(date, time(hour)))


def active_bookings(area, start, end):
    """The overlap rule again, but now the database does the work."""
    return Booking.objects.filter(slot__area=area, start__lt=end, end__gt=start)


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
'''.replace('''    return timezone.now().replace(minute=0, second=0, microsecond=0) - half_hour_shift()
''', '''    """The start of the current hour, for example 14:00 when it is 14:35."""
    return timezone.localtime().replace(minute=0, second=0, microsecond=0)
'''))
    # Search with time
    o.replace(N, "from .distance import distance_km\n", "from .availability import free_slots\nfrom .distance import distance_km\n")
    o.replace(N, '''def find_areas(lat, lng, max_km, vehicle):''', '''def find_areas(lat, lng, max_km, vehicle, start, end):''')
    o.replace(N, '''            slots = area.slots.filter(vehicle=vehicle).count()
            results.append({"area": area, "km": round(km, 1), "slots": slots})
    return sorted(results, key=lambda result: result["km"])
''', '''            slots = area.slots.filter(vehicle=vehicle).count()
            free = free_slots(area, start, end).filter(vehicle=vehicle).count()
            results.append({"area": area, "km": round(km, 1), "slots": slots, "free": free})
    # Full areas go to the end. The others are sorted by distance.
    return sorted(results, key=lambda result: (result["free"] == 0, result["km"]))
''')
    o.replace(N, "with the number of slots.", "with the number of free slots.")
    o.replace(N, '"label": str(result["slots"]),\n', '"label": str(result["free"]),\n')
    o.replace(N, '''"title": result["area"].name, "text": f"{result['slots']} slots, {result['km']} km away"}''', '''"title": result["area"].name, "kind": "" if result["free"] else "soft",
         "text": f"{result['free']} of {result['slots']} slots are free"}''')
    # Forms
    o.replace(F, '''class FindForm(BootstrapMixin, forms.Form):
    vehicle = forms.ChoiceField(choices=Vehicle.choices)
''', '''class TimeForm(BootstrapMixin, forms.Form):
    """The questions that the search and the booking share."""
    vehicle = forms.ChoiceField(choices=Vehicle.choices)
    date = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"))
    hour = forms.TypedChoiceField(
        label="Arrival time", coerce=int, choices=[(n, f"{n:02d}:00") for n in range(24)])
    hours = forms.TypedChoiceField(
        label="How long?", coerce=int, choices=[
            (1, "1 hour"), (2, "2 hours"), (3, "3 hours"), (4, "4 hours"), (8, "8 hours"), (12, "12 hours")])

    def clean(self):
        data = super().clean()
        if {"date", "hour", "hours"} <= data.keys():
            data["start"] = make_start(data["date"], data["hour"])
            data["end"] = data["start"] + timedelta(hours=data["hours"])
            if data["start"] < this_hour():
                self.add_error("hour", "This time is over. Please choose a later time.")
            elif data["start"] > this_hour() + timedelta(days=30):
                self.add_error("date", "You can book at most 30 days before.")
        return data


class BookingForm(TimeForm):
    vehicle_number = forms.CharField(max_length=12, help_text="Example: GJ01AB1234")

    def clean_vehicle_number(self):
        number = self.cleaned_data["vehicle_number"].replace(" ", "").upper()
        if not re.fullmatch(r"[A-Z]{2}[0-9]{1,2}[A-Z]{1,3}[0-9]{4}", number):
            raise forms.ValidationError("Please write a number like GJ01AB1234.")
        return number


class FindForm(TimeForm):
''')
    o.replace(F, "from django import forms\n", "import re\nfrom datetime import timedelta\n\nfrom django import forms\n")
    o.replace(F, "from .models import ParkingArea, Vehicle\n", "from .models import ParkingArea, Vehicle\nfrom .services.availability import make_start, this_hour\n")
    # Views
    o.replace(V, "import AreaForm, FindForm, SignUpForm\nfrom .models import ParkingArea\n", "import AreaForm, BookingForm, FindForm, SignUpForm\nfrom .models import ParkingArea\nfrom .services.availability import HOUR, book, free_by_hour, free_slots, this_hour\n")
    o.replace(V, '''    return render(request, "parking/area_detail.html", {"area": area})
''', '''    now = this_hour()
    return render(request, "parking/area_detail.html", {
        "area": area, "free_now": free_slots(area, now, now + HOUR),
        "hours": free_by_hour(area, now),
    })
''')
    o.replace(V, '''def find(request):
    first = {**CITY_CENTER, "vehicle": "car", "max_km": 5}
    form = FindForm(request.GET if "lat" in request.GET else first)
''', '''def first_search():
    """The next full hour, for two hours."""
    start = this_hour() + HOUR
    return {"vehicle": "car", "date": start.date(), "hour": start.hour, "hours": 2}


def find(request):
    first = {**CITY_CENTER, **first_search(), "max_km": 5}
    form = FindForm(request.GET if "lat" in request.GET else first)
''')
    o.replace(V, '''        results = find_areas(place["lat"], place["lng"], place["max_km"], place["vehicle"])
''', '''        names = ["lat", "lng", "max_km", "vehicle", "start", "end"]
        results = find_areas(**{name: place[name] for name in names})
''')
    o.replace(V, '''        "form": form, "results": results,
''', '''        "form": form, "results": results, "query": request.GET.urlencode(),
''')
    o.append(V, '''

@login_required
def booking_create(request, pk):
    area = get_object_or_404(ParkingArea, pk=pk)
    # The search page sends its time in the address, so the user does not type it again.
    form = BookingForm(request.POST or None, initial={**first_search(), **request.GET.dict()})
    if request.method == "POST" and form.is_valid():
        names = ["vehicle", "start", "end", "vehicle_number"]
        booking = book(request.user, area, **{name: form.cleaned_data[name] for name in names})
        if booking:
            messages.success(request, f"Slot {booking.slot.name} is booked for you.")
            return redirect("booking_detail", pk=booking.pk)
        form.add_error(None, "No slot is free at this time. Try another time or area.")
    return render(request, "parking/booking_form.html", {"form": form, "area": area})


@login_required
def booking_detail(request, pk):
    booking = get_object_or_404(request.user.bookings, pk=pk)
    return render(request, "parking/booking_detail.html", {"booking": booking})
''')
    o.replace("parking/urls.py", '''name="area_delete"),
''', '''name="area_delete"),
    path("areas/<int:pk>/book/", views.booking_create, name="booking_create"),
    path("bookings/<int:pk>/", views.booking_detail, name="booking_detail"),
''')
    o.page("booking_form", "Book a slot", '''
<a href="{% url 'area_detail' area.pk %}">Back to {{ area.name }}</a>
<div class="row justify-content-center">
  <div class="col-lg-7">
    <h1 class="h3 mt-2">Book a slot at {{ area.name }}</h1>
    <p class="text-secondary">Rs {{ area.price_per_hour }} per hour. We choose the first free slot for you.</p>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "parking/_fields.html" %}
      <button class="btn btn-brand" type="submit">Book my slot</button>
    </form>
  </div>
</div>''')
    o.page("booking_detail", "Parking ticket", '''
<div class="row justify-content-center">
  <div class="col-lg-6">
    <div class="card card-body text-center">
      <p class="text-secondary mb-0">Your slot at {{ booking.slot.area }}</p>
      <h1 class="ticket-slot">{{ booking.slot.name }}</h1>
      <p class="mb-1"><strong>{{ booking.start|date:"d M Y, H:i" }}</strong> to <strong>{{ booking.end|date:"d M Y, H:i" }}</strong></p>
      <p>{{ booking.slot.get_vehicle_display }} {{ booking.vehicle_number }}</p>
      <p class="mb-0">Rs {{ booking.price }} for {{ booking.hours }} hour{{ booking.hours|pluralize }}. Pay at the parking.</p>
    </div>
    <p class="mt-3"><a href="{% url 'find' %}">Find another slot</a></p>
  </div>
</div>''')
    D = "@T@area_detail.html"
    o.replace(D, '''<h2 class="h6">Slots</h2>''', '''<h2 class="h6">Slots now</h2>''')
    o.replace(D, '''<span class="slot">''', '''<span class="slot {% if slot in free_now %}free{% else %}taken{% endif %}">''')
    o.replace(D, '''C is for cars and B is for bikes.</p>
''', '''C is for cars and B is for bikes. Green slots are free this hour, grey slots are taken.</p>
    <h2 class="h6">Free slots in the next hours</h2>
    <div class="table-responsive">
      <table class="table table-sm text-center">
        <tr><th scope="row">Time</th>{% for row in hours %}<td>{{ row.start|date:"H:i" }}</td>{% endfor %}</tr>
        <tr><th scope="row">Car</th>{% for row in hours %}<td>{{ row.car }}</td>{% endfor %}</tr>
        <tr><th scope="row">Bike</th>{% for row in hours %}<td>{{ row.bike }}</td>{% endfor %}</tr>
      </table>
    </div>
    <a class="btn btn-brand btn-sm" href="{% url 'booking_create' area.pk %}">Book a slot</a>
''')
    o.append("parking/static/parking/style.css", '''
.slot.free { background: #dcfce7; border-color: #86efac; }
.slot.taken { background: #e2e8f0; color: #64748b; text-decoration: line-through; }
.ticket-slot { font-size: 4rem; font-weight: 700; color: var(--brand); }
''')
    P = "@T@find.html"
    o.replace(P, "Numbers show the slots of each area.", "Numbers show the free slots at your time.\n      Grey pins are full.")
    o.replace(P, '''  <a class="list-group-item list-group-item-action d-flex justify-content-between align-items-center"
     href="{% url 'area_detail' result.area.pk %}">
    <span>
      <strong>{{ result.area.name }}</strong><br>''', '''  <div class="list-group-item d-flex justify-content-between align-items-center">
    <span>
      <a class="fw-bold" href="{% url 'area_detail' result.area.pk %}">{{ result.area.name }}</a><br>''')
    o.replace(P, '''    <span class="text-end">{{ result.slots }} slots<br><small>Rs {{ result.area.price_per_hour }} per hour</small></span>
  </a>''', '''    <span class="text-end">
      {% if result.free %}
      <a class="btn btn-brand btn-sm me-2" href="{% url 'booking_create' result.area.pk %}?{{ query }}">Book</a>
      {% endif %}
      <strong>{% if result.free %}{{ result.free }} of {{ result.slots }} free{% else %}Full{% endif %}</strong><br>
      <small>Rs {{ result.area.price_per_hour }} per hour</small>
    </span>
  </div>''')
    # Sample bookings
    o.replace(S, "from django.core.management.base import BaseCommand\n\nfrom parking.models import ParkingArea, Slot\n", '''import random
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from parking.models import Booking, ParkingArea, Slot
from parking.services.availability import book, make_start
''')
    o.replace(S, '''class Command(BaseCommand):''', '''def add_sample_bookings():
    """Made-up bookings for today and the next 3 days, so some slots are taken."""
    Booking.objects.filter(user=None).delete()
    rng = random.Random(28)  # the same "random" bookings every time
    today = timezone.localdate()

    def sample(area, vehicle, day, hour, hours):
        start = make_start(today + timedelta(days=day), hour)
        number = f"GJ01XX{rng.randint(1, 9999):04d}"
        book(None, area, vehicle, start, start + timedelta(hours=hours), number)

    for area in ParkingArea.objects.filter(owner=None):
        for day in range(4):
            for _ in range(area.car_slots + 2):
                vehicle = rng.choice(["car", "car", "bike"])
                sample(area, vehicle, day, rng.randint(6, 21), rng.randint(1, 4))
    # The old market is always full for cars from 8:00 to 20:00.
    market = ParkingArea.objects.get(name="Old Market Parking", owner=None)
    for day in range(4):
        for hour in range(8, 20):
            for _ in range(market.car_slots):
                sample(market, "car", day, hour, 1)


class Command(BaseCommand):''')
    o.replace(S, '''            area.make_slots()
''', '''            area.make_slots()
        add_sample_bookings()
''')
    o.replace("parking/admin.py", "import ParkingArea, Slot\n", "import Booking, ParkingArea, Slot\n")
    o.append("parking/admin.py", '''

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ["slot", "start", "end", "vehicle_number", "user"]
    list_filter = ["slot__area"]
''')

LESSON = k.t(dict(
    title="Main logic: free slots and safe booking",
    goal="Find the slots that are free at the arrival time, and never book one slot for two people.",
    outcomes=["Check if two time periods overlap", "Find free slots with one database query", "Protect a booking with a transaction"],
    analogy="Think of a meeting room diary. Before you write your name, you check that nobody else wrote a time that touches yours. And only one person holds the pen.",
    concepts=[("Overlap", "Two periods overlap when each one starts before the other one ends."),
              ("Transaction", "A group of database steps that are all saved, or not saved at all."),
              ("Lock", "Others must wait until we finish, so two people cannot take the last slot.")],
    code=[("parking/services/availability.py", "def overlaps", 3, "The overlap rule", ["10-12 and 11-13 overlap.", "10-12 and 12-13 do not overlap."]),
          ("parking/services/availability.py", "def active_bookings", 8, "Free slots from the database", ["First we find the bookings that touch our time.", "`exclude` removes their slots. The rest are free."]),
          ("parking/services/availability.py", "def book(", 14, "Book one slot safely", ["`select_for_update` locks the area on big databases such as PostgreSQL.", "SQLite ignores this lock, but it lets only one booking write at a time.", "No free slot means the function returns `None`."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/find/",
    build=["Create the `Booking` model and migrate.", "Write `services/availability.py`.", "Add date, time and hours to the search form.", "Show free slots in the list and on the map.", "Create the booking form and the ticket page.", "Add sample bookings to `seed_demo.py`."],
    expected=["The list shows, for example, `3 of 6 free`", "Search for tomorrow at 11:00: Old Market Parking is full for cars", "After booking, a ticket shows your slot, time and price"],
    mistakes=[("A slot is taken at 12:00 after a 10-12 booking", "Use `<`, not `<=`. The slot is free again at 12:00."),
              ("`can't compare offset-naive and offset-aware datetimes`", "Use `timezone.make_aware` for dates from a form."),
              ("No sample bookings are visible", "Run `python manage.py seed_demo` again.")],
    task=["Write a function that checks if two periods overlap.", "Find the free slots of one area for a chosen time.", "Book the first free slot inside a transaction.", "Show a ticket after the booking."],
    done=["The same slot cannot be booked twice for the same time", "A booking from 12:00 is allowed after one that ends at 12:00"],
    extra="Let the user choose one of the free slots.",
    quiz=[("Do 9-11 and 11-13 overlap?", "No. The first one ends when the second one starts."),
          ("What does book return when the area is full?", "None."),
          ("Why do we need a lock?", "So two people cannot take the last slot at the same moment.")]))
