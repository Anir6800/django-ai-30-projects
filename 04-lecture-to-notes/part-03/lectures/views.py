from django.shortcuts import render


def home(request):
    steps = ["Add a lecture", "Make notes", "Test yourself with a quiz"]
    return render(request, "lectures/home.html", {"steps": steps})


def about(request):
    return render(request, "lectures/about.html")
