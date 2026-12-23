from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Skill-Based Team Finder</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Find teammates by skill.</p>")
