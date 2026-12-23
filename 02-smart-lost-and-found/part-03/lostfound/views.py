from django.shortcuts import render


def home(request):
    steps = ["Report your item", "See possible matches", "Claim it safely"]
    return render(request, "lostfound/home.html", {"steps": steps})


def about(request):
    return render(request, "lostfound/about.html")
