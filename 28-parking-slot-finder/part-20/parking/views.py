import calendar

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import AreaForm, BookingForm, FindForm, SignUpForm
from .models import Booking, ParkingArea, Vehicle
from .services.availability import (
    HOUR, active_bookings, book, free_by_hour, free_slots, make_start, this_hour,
)
from .services.nearby import find_areas, results_map
from .services.predict import busy_hours
from .services.stats import dashboard_stats

# The first search starts in the middle of the city.
CITY_CENTER = {"lat": 23.03, "lng": 72.578}


def home(request):
    steps = [
        {"title": "Choose place and time", "text": "Click the map and set your time."},
        {"title": "Compare parking areas", "text": "See free slots, distance and price."},
        {"title": "Book a slot", "text": "Your slot is kept for the time you choose."},
    ]
    return render(request, "parking/home.html", {"steps": steps})


def about(request):
    return render(request, "parking/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("area_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "parking/form.html", context)


def area_list(request):
    areas = ParkingArea.objects.select_related("owner")
    query = request.GET.get("q", "").strip()
    vehicle = request.GET.get("vehicle", "")
    if query:
        areas = areas.filter(Q(name__icontains=query) | Q(address__icontains=query))
    if vehicle in Vehicle.values:
        areas = areas.filter(slots__vehicle=vehicle).distinct()
    if request.GET.get("sort") == "price":
        areas = areas.order_by("price_per_hour", "name")
    page = Paginator(areas, 6).get_page(request.GET.get("page"))
    return render(request, "parking/area_list.html", {
        "page": page, "query": query, "vehicle": vehicle,
        "vehicles": Vehicle.choices, "sort": request.GET.get("sort", ""),
    })


def area_detail(request, pk):
    area = get_object_or_404(ParkingArea, pk=pk)
    now = this_hour()
    return render(request, "parking/area_detail.html", {
        "area": area, "free_now": free_slots(area, now, now + HOUR),
        "hours": free_by_hour(area, now),
    })


@login_required
def area_create(request):
    form = AreaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        area = form.save(commit=False)
        area.owner = request.user
        area.save()
        area.make_slots()
        messages.success(request, "Parking area added.")
        return redirect("area_detail", pk=area.pk)
    context = {"form": form, "heading": "Add a parking area", "map_data": pick_map(form)}
    return render(request, "parking/form.html", context)


@login_required
def area_update(request, pk):
    area = get_object_or_404(ParkingArea, pk=pk, owner=request.user)
    form = AreaForm(request.POST or None, instance=area)
    if request.method == "POST" and form.is_valid():
        form.save()
        area.make_slots()
        messages.success(request, "Parking area updated.")
        return redirect("area_detail", pk=area.pk)
    context = {"form": form, "heading": "Edit parking area", "map_data": pick_map(form)}
    return render(request, "parking/form.html", context)


@login_required
def area_delete(request, pk):
    area = get_object_or_404(ParkingArea, pk=pk, owner=request.user)
    coming = Booking.objects.filter(slot__area=area, cancelled=False, end__gt=timezone.now())
    if coming.exists():
        messages.error(request, "Someone has booked a slot here, so you cannot delete this area now.")
        return redirect("area_detail", pk=area.pk)
    if request.method == "POST":
        area.delete()
        messages.success(request, "Parking area deleted.")
        return redirect("area_list")
    return render(request, "parking/confirm_delete.html", {"object": area})


def first_search():
    """The next full hour, for two hours."""
    start = this_hour() + HOUR
    return {"vehicle": "car", "date": start.date(), "hour": start.hour, "hours": 2}


def find(request):
    first = {**CITY_CENTER, **first_search(), "max_km": 5}
    form = FindForm(request.GET if "lat" in request.GET else first)
    results, place = [], CITY_CENTER
    if form.is_valid():
        place = form.cleaned_data
        names = ["lat", "lng", "max_km", "vehicle", "start", "end"]
        results = find_areas(**{name: place[name] for name in names})
    return render(request, "parking/find.html", {
        "form": form, "results": results, "query": request.GET.urlencode(),
        "map_data": results_map(place["lat"], place["lng"], results),
    })


def pick_map(form):
    """A map for the area form. A click fills latitude and longitude."""
    center = [CITY_CENTER["lat"], CITY_CENTER["lng"]]
    if form.instance.pk:
        center = [form.instance.lat, form.instance.lng]
    return {"center": center, "zoom": 13, "markers": [], "pick": ["id_lat", "id_lng"]}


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


def area_busy(request, pk):
    area = get_object_or_404(ParkingArea, pk=pk)
    day = request.GET.get("day", "")
    weekday = int(day) if day in list("0123456") else this_hour().weekday()
    return render(request, "parking/area_busy.html", {
        "area": area, "weekday": weekday, "days": list(enumerate(calendar.day_name)),
        "day_name": calendar.day_name[weekday], "busy": busy_hours(area, weekday),
    })


@login_required
def booking_list(request):
    bookings = request.user.bookings.select_related("slot__area")
    show = request.GET.get("show", "")
    now = timezone.now()
    if show == "coming":
        bookings = bookings.filter(cancelled=False, end__gt=now)
    elif show == "finished":
        bookings = bookings.filter(cancelled=False, end__lte=now)
    elif show == "cancelled":
        bookings = bookings.filter(cancelled=True)
    page = Paginator(bookings, 10).get_page(request.GET.get("page"))
    return render(request, "parking/booking_list.html", {
        "page": page, "show": show, "tabs": ["coming", "finished", "cancelled"],
    })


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


@login_required
def dashboard(request):
    return render(request, "parking/dashboard.html", {"stats": dashboard_stats(request.user)})
