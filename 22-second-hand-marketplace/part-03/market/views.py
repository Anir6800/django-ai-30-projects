from django.shortcuts import render


def home(request):
    steps = ["Add your item", "Check the price", "Agree with an offer"]
    return render(request, "market/home.html", {"steps": steps})


def about(request):
    return render(request, "market/about.html")
