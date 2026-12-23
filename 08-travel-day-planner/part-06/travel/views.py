from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Choose a city", "text": "Start with 24 sample places."},
        {"title": "Set time and budget", "text": "Add your interests too."},
        {"title": "Follow the plan", "text": "See each stop on a map."},
    ]
    return render(request, "travel/home.html", {"steps": steps})


def about(request):
    return render(request, "travel/about.html")
