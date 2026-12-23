from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>AI Grammar and Tone Rewriter</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Fix grammar and change the tone.</p>")
