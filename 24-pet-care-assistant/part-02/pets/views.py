from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Pet Care Assistant</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Reminders and care tips for your pets.</p>")
