from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>AI Fitness Workout Generator</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>A weekly movement plan for you.</p>")
