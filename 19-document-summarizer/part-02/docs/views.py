from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>Smart Document Summarizer</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Make long documents short.</p>")
