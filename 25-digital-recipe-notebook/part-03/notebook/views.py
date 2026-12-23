from django.shortcuts import render


def home(request):
    steps = ["Write your recipes", "Plan the week", "Get one shopping list"]
    return render(request, "notebook/home.html", {"steps": steps})


def about(request):
    return render(request, "notebook/about.html")
