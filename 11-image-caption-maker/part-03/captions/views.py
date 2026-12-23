from django.shortcuts import render


def home(request):
    steps = ["Upload your photo", "Choose a topic and mood", "Copy your caption"]
    return render(request, "captions/home.html", {"steps": steps})


def about(request):
    return render(request, "captions/about.html")
