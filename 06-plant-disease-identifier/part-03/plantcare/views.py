from django.shortcuts import render


def home(request):
    steps = ["Upload a leaf photo", "Check the colours", "Read about possible diseases"]
    return render(request, "plantcare/home.html", {"steps": steps})


def about(request):
    return render(request, "plantcare/about.html")
