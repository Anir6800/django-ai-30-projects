from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Paste an email", "text": "Who wrote it and what it says."},
        {"title": "Write your points", "text": "One short answer on each line."},
        {"title": "Copy the reply", "text": "Read it, change it and copy it."},
    ]
    return render(request, "mailhelper/home.html", {"steps": steps})


def about(request):
    return render(request, "mailhelper/about.html")
