from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Online Skill Exchange</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Swap skills with other students.</p>")
