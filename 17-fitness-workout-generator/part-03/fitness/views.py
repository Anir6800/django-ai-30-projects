from django.shortcuts import render


def home(request):
    steps = ["Tell us your limits", "Get a weekly plan", "Move at your own speed"]
    return render(request, "fitness/home.html", {"steps": steps})


def about(request):
    return render(request, "fitness/about.html")
