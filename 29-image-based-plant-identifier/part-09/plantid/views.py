from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PlantForm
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


def plant_list(request):
    plants = Plant.objects.select_related("plant_type")
    return render(request, "plantid/plant_list.html", {"plants": plants})


def plant_detail(request, pk):
    plant = get_object_or_404(Plant, pk=pk)
    return render(request, "plantid/plant_detail.html", {"plant": plant})


def plant_create(request):
    form = PlantForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        plant = form.save()
        messages.success(request, "Plant added.")
        return redirect("plant_detail", pk=plant.pk)
    context = {"form": form, "heading": "Add a plant"}
    return render(request, "plantid/form.html", context)


def plant_update(request, pk):
    plant = get_object_or_404(Plant, pk=pk)
    form = PlantForm(request.POST or None, instance=plant)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Plant updated.")
        return redirect("plant_detail", pk=plant.pk)
    context = {"form": form, "heading": "Edit plant"}
    return render(request, "plantid/form.html", context)


def plant_delete(request, pk):
    plant = get_object_or_404(Plant, pk=pk)
    if request.method == "POST":
        plant.delete()
        messages.success(request, "Plant deleted.")
        return redirect("plant_list")
    return render(request, "plantid/confirm_delete.html", {"object": plant})
