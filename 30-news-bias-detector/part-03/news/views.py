from django.shortcuts import render


def home(request):
    steps = ["Add a story", "Check the words", "Read the summary and decide yourself"]
    return render(request, "news/home.html", {"steps": steps})


def about(request):
    return render(request, "news/about.html")
