from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Code Explanation and Debug Tool</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Find mistakes in Python code.</p>")
