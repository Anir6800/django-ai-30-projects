from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Upload a leaf photo", "text": "One clear leaf, close to the camera."},
        {"title": "Check the colours", "text": "It looks for yellow, brown and white."},
        {"title": "See what is possible", "text": "Read the signs and care tips."},
    ]
    return render(request, "plantcare/home.html", {"steps": steps})


def about(request):
    return render(request, "plantcare/about.html")
