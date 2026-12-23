from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PlantForm, SignUpForm
from .models import Plant


def home(request):
    steps = [
        {"title": "Upload a photo", "text": "One clear leaf, close to the camera."},
        {"title": "Answer four questions", "text": "Shape, edge, size and smell."},
        {"title": "See three matches", "text": "With points and reasons."},
    ]
    return render(request, "plantid/home.html", {"steps": steps})


def about(request):
    return render(request, "plantid/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("plant_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "plantid/form.html", context)


def plant_list(request):
    plants = Plant.objects.visible_to(request.user).select_related("plant_type")
    return render(request, "plantid/plant_list.html", {"plants": plants})


def plant_detail(request, pk):
    plant = get_object_or_404(Plant.objects.visible_to(request.user), pk=pk)
    return render(request, "plantid/plant_detail.html", {"plant": plant})


@login_required
def plant_create(request):
    form = PlantForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        plant = form.save(commit=False)
        plant.owner = request.user
        plant.save()
        messages.success(request, "Plant added.")
        return redirect("plant_detail", pk=plant.pk)
    context = {"form": form, "heading": "Add a plant"}
    return render(request, "plantid/form.html", context)


@login_required
def plant_update(request, pk):
    plant = get_object_or_404(Plant, pk=pk, owner=request.user)
    form = PlantForm(request.POST or None, instance=plant)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Plant updated.")
        return redirect("plant_detail", pk=plant.pk)
    context = {"form": form, "heading": "Edit plant"}
    return render(request, "plantid/form.html", context)


@login_required
def plant_delete(request, pk):
    plant = get_object_or_404(Plant, pk=pk, owner=request.user)
    if request.method == "POST":
        plant.delete()
        messages.success(request, "Plant deleted.")
        return redirect("plant_list")
    return render(request, "plantid/confirm_delete.html", {"object": plant})
