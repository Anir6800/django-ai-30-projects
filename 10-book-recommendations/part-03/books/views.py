from django.shortcuts import render


def home(request):
    steps = ["Rate some books", "Choose your mood", "Get books with reasons"]
    return render(request, "books/home.html", {"steps": steps})


def about(request):
    return render(request, "books/about.html")
