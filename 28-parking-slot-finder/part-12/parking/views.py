from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import AreaForm, FindForm, SignUpForm
from .models import ParkingArea
from .services.nearby import find_areas, results_map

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
    return render(request, "parking/area_list.html", {"areas": areas})


def area_detail(request, pk):
    area = get_object_or_404(ParkingArea, pk=pk)
    return render(request, "parking/area_detail.html", {"area": area})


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
    if request.method == "POST":
        area.delete()
        messages.success(request, "Parking area deleted.")
        return redirect("area_list")
    return render(request, "parking/confirm_delete.html", {"object": area})


def find(request):
    first = {**CITY_CENTER, "vehicle": "car", "max_km": 5}
    form = FindForm(request.GET if "lat" in request.GET else first)
    results, place = [], CITY_CENTER
    if form.is_valid():
        place = form.cleaned_data
        results = find_areas(place["lat"], place["lng"], place["max_km"], place["vehicle"])
    return render(request, "parking/find.html", {
        "form": form, "results": results,
        "map_data": results_map(place["lat"], place["lng"], results),
    })


def pick_map(form):
    """A map for the area form. A click fills latitude and longitude."""
    center = [CITY_CENTER["lat"], CITY_CENTER["lng"]]
    if form.instance.pk:
        center = [form.instance.lat, form.instance.lng]
    return {"center": center, "zoom": 13, "markers": [], "pick": ["id_lat", "id_lng"]}
