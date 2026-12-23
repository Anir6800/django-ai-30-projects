from django.shortcuts import render


def home(request):
    steps = ["Add your pet", "Set reminders", "Mark the work as done"]
    return render(request, "pets/home.html", {"steps": steps})


def about(request):
    return render(request, "pets/about.html")
