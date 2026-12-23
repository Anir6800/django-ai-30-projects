from django.shortcuts import render


def home(request):
    steps = ["Paste an email", "Write your points", "Check and copy the reply"]
    return render(request, "mailhelper/home.html", {"steps": steps})


def about(request):
    return render(request, "mailhelper/about.html")
