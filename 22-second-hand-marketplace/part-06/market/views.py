from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Add your item", "text": "Photos, price and condition."},
        {"title": "Check the price", "text": "See what similar items cost."},
        {"title": "Agree with an offer", "text": "Offer, counter-offer, accept."},
    ]
    return render(request, "market/home.html", {"steps": steps})


def about(request):
    return render(request, "market/about.html")
