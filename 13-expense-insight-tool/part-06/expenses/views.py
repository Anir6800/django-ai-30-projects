from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Add expenses", "text": "Type them or import a CSV file."},
        {"title": "Set a budget", "text": "A monthly limit for each category."},
        {"title": "See insights", "text": "Changes, unusual spending and tips."},
    ]
    return render(request, "expenses/home.html", {"steps": steps})


def about(request):
    return render(request, "expenses/about.html")
