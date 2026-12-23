from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Rate some books", "text": "Give 1 to 5 stars."},
        {"title": "Choose your mood", "text": "Exciting, calm, funny or thoughtful."},
        {"title": "Get suggestions", "text": "See a score and the reasons."},
    ]
    return render(request, "books/home.html", {"steps": steps})


def about(request):
    return render(request, "books/about.html")
