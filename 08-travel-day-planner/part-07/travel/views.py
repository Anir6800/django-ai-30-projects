from django.shortcuts import get_object_or_404, render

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


def place_list(request):
    places = Place.objects.all()
    return render(request, "travel/place_list.html", {"places": places})


def place_detail(request, pk):
    place = get_object_or_404(Place, pk=pk)
    return render(request, "travel/place_detail.html", {"place": place})
