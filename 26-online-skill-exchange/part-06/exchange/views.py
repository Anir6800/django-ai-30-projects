from django.shortcuts import render


def home(request):
    steps = [
        {"title": "List your skills", "text": "What you teach and what you want."},
        {"title": "Find a partner", "text": "See who can swap both ways."},
        {"title": "Start to learn", "text": "Send a request and plan it in the chat."},
    ]
    return render(request, "exchange/home.html", {"steps": steps})


def about(request):
    return render(request, "exchange/about.html")
