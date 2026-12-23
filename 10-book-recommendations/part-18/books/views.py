from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BookForm, ReadingForm, RecommendForm, SignUpForm
from .models import GENRES, MOODS, Book, Reading, Suggestion
from .services.stats import dashboard_stats
from .services.suggest import make_suggestion


def home(request):
    steps = [
        {"title": "Rate some books", "text": "Give 1 to 5 stars."},
        {"title": "Choose your mood", "text": "Exciting, calm, funny or thoughtful."},
        {"title": "Get suggestions", "text": "See a score and the reasons."},
    ]
    return render(request, "books/home.html", {"steps": steps})


def about(request):
    return render(request, "books/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("book_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "books/form.html", context)


def book_list(request):
    books = Book.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    genre = request.GET.get("genre", "")
    mood = request.GET.get("mood", "")
    if query:
        books = books.filter(Q(title__icontains=query) | Q(author__icontains=query)
                             | Q(description__icontains=query))
    if genre in dict(GENRES):
        books = books.filter(genre=genre)
    if mood in dict(MOODS):
        books = books.filter(moods__contains=mood)
    page = Paginator(books, 6).get_page(request.GET.get("page"))
    context = {"page": page, "query": query, "genre": genre, "mood": mood,
               "genres": GENRES, "moods": MOODS}
    return render(request, "books/book_list.html", context)


def book_detail(request, pk):
    book = get_object_or_404(Book.objects.visible_to(request.user), pk=pk)
    context = {"book": book}
    if request.user.is_authenticated:
        reading = Reading.objects.filter(owner=request.user, book=book).first()
        context["form"] = ReadingForm(instance=reading)
    return render(request, "books/book_detail.html", context)


@login_required
def book_create(request):
    form = BookForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        book = form.save(commit=False)
        book.owner = request.user
        book.save()
        messages.success(request, "Book added.")
        return redirect("book_detail", pk=book.pk)
    context = {"form": form, "heading": "Add a book"}
    return render(request, "books/form.html", context)


@login_required
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk, owner=request.user)
    form = BookForm(request.POST or None, instance=book)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Book updated.")
        return redirect("book_detail", pk=book.pk)
    return render(request, "books/form.html", {"form": form, "heading": "Edit book"})


@login_required
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk, owner=request.user)
    if request.method == "POST":
        book.delete()
        messages.success(request, "Book deleted.")
        return redirect("book_list")
    return render(request, "books/confirm_delete.html", {"object": book})


@login_required
def reading_list(request):
    readings = request.user.readings.select_related("book")
    status = request.GET.get("status", "")
    if status in dict(Reading.STATUS):
        readings = readings.filter(status=status)
    page = Paginator(readings, 10).get_page(request.GET.get("page"))
    context = {"page": page, "status": status, "statuses": Reading.STATUS}
    return render(request, "books/reading_list.html", context)


@login_required
def reading_save(request, pk):
    book = get_object_or_404(Book.objects.visible_to(request.user), pk=pk)
    reading = Reading.objects.filter(owner=request.user, book=book).first()
    reading = reading or Reading(owner=request.user, book=book)
    form = ReadingForm(request.POST or None, instance=reading)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your reading list is updated.")
        return redirect("reading_list")
    return render(request, "books/form.html", {"form": form, "heading": book.title})


@login_required
def reading_delete(request, pk):
    reading = get_object_or_404(Reading, pk=pk, owner=request.user)
    if request.method == "POST":
        reading.delete()
        messages.success(request, "Removed from your reading list.")
        return redirect("reading_list")
    return render(request, "books/confirm_delete.html", {"object": reading})


@login_required
def suggest(request):
    form = RecommendForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        suggestion = make_suggestion(request.user, **form.cleaned_data)
        return redirect("suggestion_detail", pk=suggestion.pk)
    return render(request, "books/suggest.html", {"form": form})


@login_required
def suggestion_list(request):
    suggestions = request.user.suggestions.all()
    return render(request, "books/suggestion_list.html", {"suggestions": suggestions})


@login_required
def suggestion_detail(request, pk):
    suggestion = get_object_or_404(Suggestion, pk=pk, owner=request.user)
    return render(request, "books/suggestion_detail.html", {"result": suggestion})


@login_required
def suggestion_delete(request, pk):
    suggestion = get_object_or_404(Suggestion, pk=pk, owner=request.user)
    if request.method == "POST":
        suggestion.delete()
        messages.success(request, "Suggestions deleted.")
        return redirect("suggestion_list")
    return render(request, "books/confirm_delete.html", {"object": suggestion})


@login_required
def dashboard(request):
    return render(request, "books/dashboard.html", {"stats": dashboard_stats(request.user)})
