from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Upload your photo", "text": "JPG, PNG or WEBP."},
        {"title": "Choose a topic and mood", "text": "Happy, calm, funny or proud."},
        {"title": "Copy your caption", "text": "Three captions and hashtags."},
    ]
    return render(request, "captions/home.html", {"steps": steps})


def about(request):
    return render(request, "captions/about.html")
