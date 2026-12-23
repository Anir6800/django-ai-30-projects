from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>AI News Summary and Bias Detector</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Read news with open eyes.</p>")
