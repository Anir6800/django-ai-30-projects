from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import PlaceForm, SignUpForm, TripForm
from .models import Interest, Place, Plan, Trip
from .services.maps import city_center, place_marker, route_map
from .services.planning import save_plan
from .services.stats import dashboard_stats


def home(request):
    steps = [
        {"title": "Choose a city", "text": "Start with 24 sample places."},
        {"title": "Set time and budget", "text": "Add your interests too."},
        {"title": "Follow the plan", "text": "See each stop on a map."},
    ]
    return render(request, "travel/home.html", {"steps": steps})


def about(request):
    return render(request, "travel/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("place_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "travel/form.html", context)


def place_list(request):
    places = Place.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    interest = request.GET.get("interest", "")
    if query:
        places = places.filter(
            Q(name__icontains=query)
            | Q(city__icontains=query)
            | Q(about__icontains=query)
        )
    if interest:
        places = places.filter(interest=interest)
    page = Paginator(places, 9).get_page(request.GET.get("page"))
    return render(request, "travel/place_list.html", {
        "page": page, "query": query, "interest": interest, "interests": Interest.choices,
    })


def place_detail(request, pk):
    place = get_object_or_404(Place.objects.visible_to(request.user), pk=pk)
    return render(request, "travel/place_detail.html", {"place": place})


@login_required
def place_create(request):
    form = PlaceForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        place = form.save(commit=False)
        place.owner = request.user
        place.save()
        messages.success(request, "Place added.")
        return redirect("place_detail", pk=place.pk)
    return render(request, "travel/form.html", {"form": form, "heading": "Add a place"})


@login_required
def place_update(request, pk):
    place = get_object_or_404(Place, pk=pk, owner=request.user)
    form = PlaceForm(request.POST or None, instance=place)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Place updated.")
        return redirect("place_detail", pk=place.pk)
    return render(request, "travel/form.html", {"form": form, "heading": "Edit place"})


@login_required
def place_delete(request, pk):
    place = get_object_or_404(Place, pk=pk, owner=request.user)
    if request.method == "POST":
        place.delete()
        messages.success(request, "Place deleted.")
        return redirect("place_list")
    return render(request, "travel/confirm_delete.html", {"object": place})


@login_required
def trip_create(request):
    visible = Place.objects.visible_to(request.user)
    cities = sorted(set(visible.values_list("city", flat=True)))
    if not cities:
        messages.error(request, "Add a place first.")
        return redirect("place_create")
    city = request.GET.get("city")
    if city not in cities:
        city = cities[0]
    places = list(visible.filter(city=city))
    center = city_center(places)
    form = TripForm(request.POST or None, initial={
        "date": timezone.localdate() + timedelta(days=1),
        "start_lat": round(center[0], 4), "start_lng": round(center[1], 4),
        "interests": ["history", "nature", "food"],
    })
    if request.method == "POST" and form.is_valid():
        trip = form.save(commit=False)
        trip.owner, trip.city = request.user, city
        trip.save()
        return redirect("trip_detail", pk=trip.pk)
    return render(request, "travel/trip_form.html", {
        "form": form, "city": city, "cities": cities, "places": places,
        "map_data": {
            "center": center, "pick": ["id_start_lat", "id_start_lng"],
            "markers": [place_marker(p, n) for n, p in enumerate(places, start=1)],
        },
    })


@login_required
def trip_detail(request, pk):
    trip = get_object_or_404(Trip, pk=pk, owner=request.user)
    if request.method == "POST":
        plan = save_plan(trip)
        return redirect("plan_detail", pk=plan.pk)
    context = {"trip": trip, "places": trip.places()}
    return render(request, "travel/trip_detail.html", context)


@login_required
def trip_delete(request, pk):
    trip = get_object_or_404(Trip, pk=pk, owner=request.user)
    if request.method == "POST":
        trip.delete()
        messages.success(request, "Trip deleted.")
        return redirect("trip_create")
    return render(request, "travel/confirm_delete.html", {"object": trip})


@login_required
def plan_list(request):
    plans = Plan.objects.filter(trip__owner=request.user).select_related("trip")
    city = request.GET.get("city", "")
    cities = sorted(set(plans.values_list("trip__city", flat=True)))
    if city:
        plans = plans.filter(trip__city=city)
    page = Paginator(plans, 10).get_page(request.GET.get("page"))
    return render(request, "travel/plan_list.html", {"page": page, "city": city, "cities": cities})


@login_required
def plan_detail(request, pk):
    plan = get_object_or_404(Plan, pk=pk, trip__owner=request.user)
    return render(request, "travel/plan_detail.html", {
        "result": plan, "trip": plan.trip, "map_data": route_map(plan.trip, plan.stops),
    })


@login_required
def plan_delete(request, pk):
    plan = get_object_or_404(Plan, pk=pk, trip__owner=request.user)
    if request.method == "POST":
        plan.delete()
        messages.success(request, "Plan deleted.")
        return redirect("plan_list")
    return render(request, "travel/confirm_delete.html", {"object": plan})


@login_required
def dashboard(request):
    return render(request, "travel/dashboard.html", {"stats": dashboard_stats(request.user)})
