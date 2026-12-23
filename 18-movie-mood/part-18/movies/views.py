from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import MovieForm, PickForm, SignUpForm, WatchForm
from .models import GENRES, LANGUAGES, MOODS, Movie, Pick, WatchItem
from .services.make_pick import make_pick
from .services.stats import dashboard_stats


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
    query = request.GET.get("q", "").strip()
    genre = request.GET.get("genre", "")
    language = request.GET.get("language", "")
    mood = request.GET.get("mood", "")
    if query:
        movies = movies.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if genre in dict(GENRES):
        movies = movies.filter(genre=genre)
    if language in dict(LANGUAGES):
        movies = movies.filter(language=language)
    if mood in dict(MOODS):
        movies = movies.filter(moods__contains=mood)
    page = Paginator(movies, 6).get_page(request.GET.get("page"))
    filters = [
        ("genre", "All genres", GENRES, genre),
        ("language", "All languages", LANGUAGES, language),
        ("mood", "All moods", MOODS, mood),
    ]
    context = {"page": page, "query": query, "filters": filters}
    return render(request, "movies/movie_list.html", context)


def movie_detail(request, pk):
    movie = get_object_or_404(Movie.objects.visible_to(request.user), pk=pk)
    context = {"movie": movie}
    if request.user.is_authenticated:
        item = WatchItem.objects.filter(owner=request.user, movie=movie).first()
        context["form"] = WatchForm(instance=item)
    return render(request, "movies/movie_detail.html", context)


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


@login_required
def watchlist(request):
    items = request.user.watchlist.select_related("movie")
    status = request.GET.get("status", "")
    if status in dict(WatchItem.STATUS):
        items = items.filter(status=status)
    page = Paginator(items, 10).get_page(request.GET.get("page"))
    context = {"page": page, "status": status, "statuses": WatchItem.STATUS}
    return render(request, "movies/watchlist.html", context)


@login_required
def watch_save(request, pk):
    movie = get_object_or_404(Movie.objects.visible_to(request.user), pk=pk)
    item = WatchItem.objects.filter(owner=request.user, movie=movie).first()
    item = item or WatchItem(owner=request.user, movie=movie)
    form = WatchForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your watchlist is updated.")
        return redirect("watchlist")
    return render(request, "movies/form.html", {"form": form, "heading": movie.title})


@login_required
def watch_delete(request, pk):
    item = get_object_or_404(WatchItem, pk=pk, owner=request.user)
    if request.method == "POST":
        item.delete()
        messages.success(request, "Removed from your watchlist.")
        return redirect("watchlist")
    return render(request, "movies/confirm_delete.html", {"object": item})


@login_required
def pick(request):
    form = PickForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        result = make_pick(request.user, **form.cleaned_data)
        return redirect("pick_detail", pk=result.pk)
    return render(request, "movies/pick.html", {"form": form})


@login_required
def pick_list(request):
    return render(request, "movies/pick_list.html", {"picks": request.user.picks.all()})


@login_required
def pick_detail(request, pk):
    result = get_object_or_404(Pick, pk=pk, owner=request.user)
    return render(request, "movies/pick_detail.html", {"result": result})


@login_required
def pick_delete(request, pk):
    result = get_object_or_404(Pick, pk=pk, owner=request.user)
    if request.method == "POST":
        result.delete()
        messages.success(request, "Result deleted.")
        return redirect("pick_list")
    return render(request, "movies/confirm_delete.html", {"object": result})


@login_required
def dashboard(request):
    return render(request, "movies/dashboard.html", {"stats": dashboard_stats(request.user)})
