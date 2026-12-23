import kit
from text import k

def code(o):
    o = k.ops(o)
    M, V, A = "parking/models.py", "parking/views.py", "parking/services/availability.py"
    o.replace(M, '''    price = models.PositiveIntegerField("price (Rs)")

''', '''    price = models.PositiveIntegerField("price (Rs)")
    cancelled = models.BooleanField(default=False)

''')
    o.replace(M, '''        return round((self.end - self.start).total_seconds() / 3600)
''', '''        return round((self.end - self.start).total_seconds() / 3600)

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
''')
    o.migration("booking_cancelled")
    o.replace(A, '''    return Booking.objects.filter(slot__area=area, start__lt=end, end__gt=start)
''', '''    return Booking.objects.filter(
        slot__area=area, cancelled=False, start__lt=end, end__gt=start)
''')
    o.append(V, '''

@login_required
def booking_list(request):
    bookings = request.user.bookings.select_related("slot__area")
    return render(request, "parking/booking_list.html", {"bookings": bookings})


@login_required
@require_POST
def booking_cancel(request, pk):
    booking = get_object_or_404(request.user.bookings, pk=pk)
    if booking.can_cancel:
        booking.cancelled = True
        booking.save()
        messages.success(request, "Booking cancelled. The slot is free again.")
    else:
        messages.error(request, "This booking cannot be cancelled now.")
    return redirect("booking_list")


@login_required
def area_bookings(request, pk):
    """Today's list for the owner of the parking area. Nobody else can open it."""
    area = get_object_or_404(ParkingArea, pk=pk, owner=request.user)
    midnight = make_start(timezone.localdate(), 0)
    bookings = active_bookings(area, midnight, midnight + 24 * HOUR).order_by("start")
    return render(request, "parking/area_bookings.html", {
        "area": area, "bookings": bookings.select_related("slot"),
    })
''')
    o.replace(V, "import HOUR, book, free_by_hour, free_slots, this_hour\n", '''import (
    HOUR, active_bookings, book, free_by_hour, free_slots, make_start, this_hour,
)
''')
    o.replace(V, "import get_object_or_404, redirect, render\n", "import get_object_or_404, redirect, render\nfrom django.utils import timezone\nfrom django.views.decorators.http import require_POST\n")
    o.replace(V, '''    if request.method == "POST":
        area.delete()
''', '''    coming = Booking.objects.filter(slot__area=area, cancelled=False, end__gt=timezone.now())
    if coming.exists():
        messages.error(request, "Someone has booked a slot here, so you cannot delete this area now.")
        return redirect("area_detail", pk=area.pk)
    if request.method == "POST":
        area.delete()
''')
    o.replace(V, "from .models import ParkingArea\n", "from .models import Booking, ParkingArea\n")
    o.replace("parking/urls.py", '''    path("bookings/<int:pk>/", views''', '''    path("areas/<int:pk>/bookings/", views.area_bookings, name="area_bookings"),
    path("bookings/", views.booking_list, name="booking_list"),
    path("bookings/<int:pk>/cancel/", views.booking_cancel, name="booking_cancel"),
    path("bookings/<int:pk>/", views''')
    o.page("booking_list", "My bookings", '''
<h1 class="h3">My bookings</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Start</th><th>Parking area</th><th>Slot</th><th>Hours</th><th>Price</th><th>Status</th><th></th></tr></thead>
    <tbody>
      {% for booking in bookings %}
      <tr>
        <td>{{ booking.start|date:"d M Y, H:i" }}</td>
        <td>{{ booking.slot.area }}</td>
        <td><a href="{% url 'booking_detail' booking.pk %}">{{ booking.slot.name }}</a></td>
        <td>{{ booking.hours }}</td>
        <td>Rs {{ booking.price }}</td>
        <td>{{ booking.state }}</td>
        <td>
          {% if booking.can_cancel %}
          <form method="post" action="{% url 'booking_cancel' booking.pk %}">
            {% csrf_token %}
            <button class="btn btn-outline-danger btn-sm">Cancel</button>
          </form>
          {% endif %}
        </td>
      </tr>
      {% empty %}
      <tr><td colspan="7">No bookings yet. <a href="{% url 'find' %}">Find parking</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>''')
    o.page("area_bookings", "Bookings today", '''
<a href="{% url 'area_detail' area.pk %}">Back to {{ area.name }}</a>
<h1 class="h3 mt-2">Bookings today at {{ area.name }}</h1>
<p class="text-secondary">Vehicle numbers are private. Use them only to check the slots.</p>
<div class="table-responsive">
  <table class="table bg-white">
    <thead><tr><th>Slot</th><th>Time</th><th>Vehicle</th><th>To pay</th></tr></thead>
    <tbody>
      {% for booking in bookings %}
      <tr>
        <td>{{ booking.slot.name }}</td>
        <td>{{ booking.start|date:"d M, H:i" }} to {{ booking.end|date:"d M, H:i" }}</td>
        <td>{{ booking.vehicle_number }}</td>
        <td>Rs {{ booking.price }}</td>
      </tr>
      {% empty %}
      <tr><td colspan="4">No bookings today.</td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>''')
    o.replace("@T@area_detail.html", '''">Busy hours</a>
''', '''">Busy hours</a>
    {% if area.owner == user %}
    <a class="btn btn-outline-secondary btn-sm" href="{% url 'area_bookings' area.pk %}">Bookings today</a>
    {% endif %}
''')
    o.replace("@T@booking_detail.html", '''    <p class="mt-3"><a href="{% url 'find' %}">Find another slot</a></p>''', '''    <p class="mt-3">
      Status: <strong>{{ booking.state }}</strong>.
      <a href="{% url 'booking_list' %}">All my bookings</a>
    </p>''')
    o.replace("@T@base.html", '''">Find parking</a></li>
''', '''">Find parking</a></li>
          {% if user.is_authenticated %}
          <li class="nav-item"><a class="nav-link" href="{% url 'booking_list' %}">My bookings</a></li>
          {% endif %}
''')
    o.replace("parking/admin.py", '"vehicle_number", "user"]', '"vehicle_number", "user", "cancelled"]')

LESSON = k.t(dict(
    title="Booking history and cancelling",
    goal="Show each user's bookings, allow cancelling before the start, and give the owner a list for today.",
    outcomes=["Show history for one user", "Calculate a status from the time", "Give each person only the data they need"],
    analogy="It is like a train ticket. You can see all your tickets, and you can cancel before the train leaves, but not after.",
    concepts=[("Calculated status", "Coming, Now and Finished depend on the clock, so we do not save them."),
              ("Soft delete", "We mark a booking as cancelled and keep the row, so the history stays complete."),
              ("Need to know", "Only the parking owner sees vehicle numbers, because the owner must check them.")],
    code=[("parking/models.py", "def state", 7, "Status from the clock", ["The order of the checks matters.", "Nothing must be updated in the database later."]),
          ("parking/services/availability.py", "def active_bookings", 4, "Cancelled bookings do not count", ["One new condition makes the slot free again everywhere.", "Search, map and booking all use this function."]),
          ("parking/views.py", "def booking_cancel", 9, "Cancel safely", ["We search only in the user's own bookings.", "The rule is checked again here, not only in the page."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/bookings/",
    build=["Add the `cancelled` field and migrate.", "Write `state` and `can_cancel` in the model.", "Ignore cancelled bookings in `active_bookings`.", "Create the My bookings page with a Cancel button.", "Create the Bookings today page for the owner.", "Stop the owner from deleting an area that has coming bookings."],
    expected=["My bookings shows slot, price and status", "A cancelled slot can be booked again", "Only the owner can open Bookings today"],
    mistakes=[("The slot stays taken after cancelling", "Add `cancelled=False` in `active_bookings`."),
              ("`405 Method Not Allowed`", "Cancel needs a POST form, not a link."),
              ("The status never changes", "Do not save it. Calculate it with a `@property`.")],
    task=["Show a list of the user's own bookings.", "Show Coming, Now, Finished or Cancelled.", "Allow cancelling only before the start.", "Show today's bookings to the area owner."],
    done=["After cancelling, the slot is free in the search", "User B gets a 404 on user A's booking"],
    extra="Send an email when a booking is cancelled (use Django's console email).",
    quiz=[("Why do we keep cancelled bookings?", "So the history stays complete."),
          ("Why is the status not saved in the database?", "It changes with the clock, so we calculate it."),
          ("Who may see the vehicle numbers?", "The person who booked and the owner of the parking area.")]))
