from django.shortcuts import render


def home(request):
    steps = ["Paste your code", "Run the check", "See mistakes and an explanation"]
    return render(request, "codehelper/home.html", {"steps": steps})


def about(request):
    return render(request, "codehelper/about.html")
