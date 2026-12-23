from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Digital Recipe Notebook</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Keep recipes and plan the week.</p>")
