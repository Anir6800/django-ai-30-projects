from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Check in", "text": "Choose your mood and write a few lines."},
        {"title": "Keep it private", "text": "Only you can open it. A PIN is optional."},
        {"title": "Notice patterns", "text": "See which words appear on better days."},
    ]
    return render(request, "journal/home.html", {"steps": steps})


def about(request):
    return render(request, "journal/about.html")
