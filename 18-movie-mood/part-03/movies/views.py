from django.shortcuts import render


def home(request):
    steps = ["Choose a mood", "Set your limits", "Get films with reasons"]
    return render(request, "movies/home.html", {"steps": steps})


def about(request):
    return render(request, "movies/about.html")
