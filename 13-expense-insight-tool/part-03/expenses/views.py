from django.shortcuts import render


def home(request):
    steps = ["Add expenses", "Set a budget", "See what changed"]
    return render(request, "expenses/home.html", {"steps": steps})


def about(request):
    return render(request, "expenses/about.html")
