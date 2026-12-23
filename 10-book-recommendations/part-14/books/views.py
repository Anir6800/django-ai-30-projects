from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BookForm, ReadingForm, RecommendForm, SignUpForm
from .models import Book, Reading
from .services.ai import get_note
from .services.recommender import recommend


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
    return render(request, "books/book_list.html", {"books": books})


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
    return render(request, "books/reading_list.html", {"readings": readings})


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
    context = {"form": form}
    if request.method == "POST" and form.is_valid():
        books = Book.objects.visible_to(request.user)
        if form.cleaned_data["genre"]:
            books = books.filter(genre=form.cleaned_data["genre"])
        readings = request.user.readings.select_related("book")
        items = recommend(books, readings, form.cleaned_data["moods"])
        liked = [reading.book.title for reading in readings if (reading.rating or 0) >= 4]
        note, source = get_note(items, liked[:5])
        context["result"] = {"items": items, "note": note, "note_source": source}
    return render(request, "books/suggest.html", context)
