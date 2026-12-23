from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>AI Mock Interview Room</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Practise interview questions.</p>")
