from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Choose a service", "text": "Tutor, electrician, plumber and more."},
        {"title": "Compare nearby workers", "text": "See distance, rating and price."},
        {"title": "Book and review", "text": "Send a request and rate the work."},
    ]
    return render(request, "services_app/home.html", {"steps": steps})


def about(request):
    return render(request, "services_app/about.html")
