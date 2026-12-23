from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Movie Mood Recommendation App</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Find a film for tonight.</p>")
