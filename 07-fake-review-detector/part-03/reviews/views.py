from django.shortcuts import render


def home(request):
    steps = ["Add a review", "Run the check", "See the reasons"]
    return render(request, "reviews/home.html", {"steps": steps})


def about(request):
    return render(request, "reviews/about.html")
