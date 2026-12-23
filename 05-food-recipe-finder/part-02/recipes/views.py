from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>AI Food Recipe Finder</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Find recipes for the food you have.</p>")
