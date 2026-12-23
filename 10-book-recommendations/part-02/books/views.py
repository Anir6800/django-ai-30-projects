from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>AI Book Recommendation Platform</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Find your next book.</p>")
