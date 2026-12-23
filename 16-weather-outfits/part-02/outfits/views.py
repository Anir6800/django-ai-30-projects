from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Weather-Based Outfit Recommender</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Dress for the weather.</p>")
