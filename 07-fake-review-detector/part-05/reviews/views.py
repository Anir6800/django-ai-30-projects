from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Add a review", "text": "Type one or import a CSV file."},
        {"title": "Run the check", "text": "Rules and a small model read it."},
        {"title": "See the reasons", "text": "Get a score and every sign found."},
    ]
    return render(request, "reviews/home.html", {"steps": steps})


def about(request):
    return render(request, "reviews/about.html")
