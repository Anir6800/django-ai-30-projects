from django.shortcuts import render


def home(request):
    steps = ["Add your clothes", "Choose city and occasion", "Get outfits with reasons"]
    return render(request, "outfits/home.html", {"steps": steps})


def about(request):
    return render(request, "outfits/about.html")
