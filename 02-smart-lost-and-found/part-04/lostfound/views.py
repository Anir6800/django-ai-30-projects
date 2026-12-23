from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Report your item", "text": "Say what it is, where and when."},
        {"title": "See possible matches", "text": "Every match shows its reasons."},
        {"title": "Claim it safely", "text": "Contact is shown only after that."},
    ]
    return render(request, "lostfound/home.html", {"steps": steps})


def about(request):
    return render(request, "lostfound/about.html")
