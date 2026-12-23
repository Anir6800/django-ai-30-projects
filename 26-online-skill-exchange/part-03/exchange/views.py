from django.shortcuts import render


def home(request):
    steps = ["List your skills", "Find a partner", "Send a request and chat"]
    return render(request, "exchange/home.html", {"steps": steps})


def about(request):
    return render(request, "exchange/about.html")
