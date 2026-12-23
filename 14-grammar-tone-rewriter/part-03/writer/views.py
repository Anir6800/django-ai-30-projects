from django.shortcuts import render


def home(request):
    steps = ["Write a draft", "Choose a tone", "See every change"]
    return render(request, "writer/home.html", {"steps": steps})


def about(request):
    return render(request, "writer/about.html")
