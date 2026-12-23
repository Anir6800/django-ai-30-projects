from django.shortcuts import render


def home(request):
    steps = ["Add the need", "See matching donors", "Ask and wait for a yes"]
    return render(request, "donors/home.html", {"steps": steps})


def about(request):
    return render(request, "donors/about.html")
