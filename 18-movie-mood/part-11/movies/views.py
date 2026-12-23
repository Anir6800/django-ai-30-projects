from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import MovieForm, SignUpForm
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


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("movie_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "movies/form.html", context)


def movie_list(request):
    movies = Movie.objects.visible_to(request.user)
    return render(request, "movies/movie_list.html", {"movies": movies})


def movie_detail(request, pk):
    movie = get_object_or_404(Movie.objects.visible_to(request.user), pk=pk)
    return render(request, "movies/movie_detail.html", {"movie": movie})


@login_required
def movie_create(request):
    form = MovieForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        movie = form.save(commit=False)
        movie.owner = request.user
        movie.save()
        messages.success(request, "Film added.")
        return redirect("movie_detail", pk=movie.pk)
    context = {"form": form, "heading": "Add a film"}
    return render(request, "movies/form.html", context)


@login_required
def movie_update(request, pk):
    movie = get_object_or_404(Movie, pk=pk, owner=request.user)
    form = MovieForm(request.POST or None, instance=movie)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Film updated.")
        return redirect("movie_detail", pk=movie.pk)
    return render(request, "movies/form.html", {"form": form, "heading": "Edit film"})


@login_required
def movie_delete(request, pk):
    movie = get_object_or_404(Movie, pk=pk, owner=request.user)
    if request.method == "POST":
        movie.delete()
        messages.success(request, "Film deleted.")
        return redirect("movie_list")
    return render(request, "movies/confirm_delete.html", {"object": movie})
