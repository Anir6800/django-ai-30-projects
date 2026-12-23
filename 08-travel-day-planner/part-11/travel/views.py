from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PlaceForm, SignUpForm
from .models import Place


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
    return render(request, "travel/place_list.html", {"places": places})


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
