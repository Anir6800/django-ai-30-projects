from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Fake Product Review Detector</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Find suspicious signs in product reviews.</p>")
