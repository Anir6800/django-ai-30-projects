from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Smart Lost-and-Found Matcher</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Bring lost items back to their owners.</p>")
