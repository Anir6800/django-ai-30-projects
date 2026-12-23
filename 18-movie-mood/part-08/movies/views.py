from django.shortcuts import get_object_or_404, redirect, render

from .forms import MovieForm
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


def movie_create(request):
    form = MovieForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        movie = form.save()
        return redirect("movie_detail", pk=movie.pk)
    context = {"form": form, "heading": "Add a film"}
    return render(request, "movies/form.html", context)
