from django.shortcuts import get_object_or_404, render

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
