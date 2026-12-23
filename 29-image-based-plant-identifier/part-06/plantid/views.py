from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Upload a photo", "text": "One clear leaf, close to the camera."},
        {"title": "Answer four questions", "text": "Shape, edge, size and smell."},
        {"title": "See three matches", "text": "With points and reasons."},
    ]
    return render(request, "plantid/home.html", {"steps": steps})


def about(request):
    return render(request, "plantid/about.html")
