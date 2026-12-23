from django.shortcuts import render


def home(request):
    steps = ["Choose a city", "Set time and budget", "Follow your day plan"]
    return render(request, "travel/home.html", {"steps": steps})


def about(request):
    return render(request, "travel/about.html")
