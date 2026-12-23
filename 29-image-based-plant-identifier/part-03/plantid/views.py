from django.shortcuts import render


def home(request):
    steps = ["Upload a photo", "Answer four questions", "See the three closest plants"]
    return render(request, "plantid/home.html", {"steps": steps})


def about(request):
    return render(request, "plantid/about.html")
