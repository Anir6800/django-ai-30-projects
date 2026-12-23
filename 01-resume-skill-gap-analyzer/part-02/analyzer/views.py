from django.http import HttpResponse


def home(request):
    return HttpResponse("<h1>AI Resume Skill-Gap Analyzer</h1>")


def about(request):
    return HttpResponse("<h1>About</h1><p>Find your missing skills.</p>")
