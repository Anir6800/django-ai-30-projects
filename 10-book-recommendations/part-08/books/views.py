from django.shortcuts import get_object_or_404, redirect, render

from .forms import BookForm
from .models import Book


def home(request):
    steps = [
        {"title": "Rate some books", "text": "Give 1 to 5 stars."},
        {"title": "Choose your mood", "text": "Exciting, calm, funny or thoughtful."},
        {"title": "Get suggestions", "text": "See a score and the reasons."},
    ]
    return render(request, "books/home.html", {"steps": steps})


def about(request):
    return render(request, "books/about.html")


def book_list(request):
    books = Book.objects.all()
    return render(request, "books/book_list.html", {"books": books})


def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    return render(request, "books/book_detail.html", {"book": book})


def book_create(request):
    form = BookForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        book = form.save()
        return redirect("book_detail", pk=book.pk)
    context = {"form": form, "heading": "Add a book"}
    return render(request, "books/form.html", context)
