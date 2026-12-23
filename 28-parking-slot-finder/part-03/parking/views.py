from django.shortcuts import render


def home(request):
    steps = ["Choose place and time", "Compare parking areas", "Book a free slot"]
    return render(request, "parking/home.html", {"steps": steps})


def about(request):
    return render(request, "parking/about.html")
