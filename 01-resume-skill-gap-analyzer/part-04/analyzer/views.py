from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Upload your resume", "text": "PDF or text file."},
        {"title": "Choose a job", "text": "Use a sample or add your own."},
        {"title": "See the gap", "text": "Get a score and missing skills."},
    ]
    return render(request, "analyzer/home.html", {"steps": steps})


def about(request):
    return render(request, "analyzer/about.html")
