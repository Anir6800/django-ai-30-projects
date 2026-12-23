from django.shortcuts import render


def home(request):
    steps = ["Add a document", "Choose the length", "Read the summary and keywords"]
    return render(request, "docs/home.html", {"steps": steps})


def about(request):
    return render(request, "docs/about.html")
