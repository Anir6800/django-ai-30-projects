from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Choose a mood", "text": "Funny, exciting, relaxing or more."},
        {"title": "Set your limits", "text": "Genre, language and free time."},
        {"title": "Get films", "text": "See a score and the reasons."},
    ]
    return render(request, "movies/home.html", {"steps": steps})


def about(request):
    return render(request, "movies/about.html")
