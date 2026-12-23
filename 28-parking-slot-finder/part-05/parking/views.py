from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Choose place and time", "text": "Click the map and set your time."},
        {"title": "Compare parking areas", "text": "See free slots, distance and price."},
        {"title": "Book a slot", "text": "Your slot is kept for the time you choose."},
    ]
    return render(request, "parking/home.html", {"steps": steps})


def about(request):
    return render(request, "parking/about.html")
