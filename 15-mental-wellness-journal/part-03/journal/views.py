from django.shortcuts import render


def home(request):
    steps = ["Check in", "Keep it private", "Notice your patterns"]
    return render(request, "journal/home.html", {"steps": steps})


def about(request):
    return render(request, "journal/about.html")
