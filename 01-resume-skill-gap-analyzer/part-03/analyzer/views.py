from django.shortcuts import render


def home(request):
    steps = ["Upload your resume", "Choose a job", "See your missing skills"]
    return render(request, "analyzer/home.html", {"steps": steps})


def about(request):
    return render(request, "analyzer/about.html")
