from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Add a story", "text": "Paste text or the text of an RSS feed."},
        {"title": "Check the words", "text": "Marked words come with a reason."},
        {"title": "Decide yourself", "text": "Signs in the language are not proof."},
    ]
    return render(request, "news/home.html", {"steps": steps})


def about(request):
    return render(request, "news/about.html")
