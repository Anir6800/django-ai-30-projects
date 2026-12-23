from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Smart Parking Slot Finder</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Find a free parking slot nearby.</p>")
