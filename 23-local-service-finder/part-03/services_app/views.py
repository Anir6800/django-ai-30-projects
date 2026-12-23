from django.shortcuts import render


def home(request):
    steps = ["Choose a service", "Compare nearby workers", "Send a booking request"]
    return render(request, "services_app/home.html", {"steps": steps})


def about(request):
    return render(request, "services_app/about.html")
