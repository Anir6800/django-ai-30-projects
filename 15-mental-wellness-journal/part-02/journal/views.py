from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Mental Wellness Journal</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>A private mood journal.</p>")
