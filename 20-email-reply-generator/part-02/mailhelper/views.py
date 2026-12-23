from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>AI Email Reply Generator</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Write polite email replies.</p>")
