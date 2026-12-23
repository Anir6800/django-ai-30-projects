from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>AI Language Pronunciation Assistant</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Practise speaking new languages.</p>")
