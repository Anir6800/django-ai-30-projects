from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Voice Lecture-to-Notes Converter</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Turn lectures into notes.</p>")
