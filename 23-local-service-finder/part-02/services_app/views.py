from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Local Service Finder</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Find tutors and repair workers nearby.</p>")
