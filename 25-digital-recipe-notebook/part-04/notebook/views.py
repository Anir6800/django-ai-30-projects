from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Write your recipes", "text": "Add ingredients with amounts."},
        {"title": "Plan the week", "text": "Choose a dish and the number of people."},
        {"title": "Go shopping", "text": "Tick each item when you buy it."},
    ]
    return render(request, "notebook/home.html", {"steps": steps})


def about(request):
    return render(request, "notebook/about.html")
