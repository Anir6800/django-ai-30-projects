from django.shortcuts import get_object_or_404, render

from .models import Movie


def home(request):
    steps = [
        {"title": "Choose a mood", "text": "Funny, exciting, relaxing or more."},
        {"title": "Set your limits", "text": "Genre, language and free time."},
        {"title": "Get films", "text": "See a score and the reasons."},
    ]
    return render(request, "movies/home.html", {"steps": steps})


def about(request):
    return render(request, "movies/about.html")


def movie_list(request):
    movies = Movie.objects.all()
    return render(request, "movies/movie_list.html", {"movies": movies})


def movie_detail(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    return render(request, "movies/movie_detail.html", {"movie": movie})
