from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Choose a phrase", "text": "English, Hindi, French or Spanish."},
        {"title": "Listen and speak", "text": "Use the microphone or type."},
        {"title": "See your words", "text": "Correct, close and missed words."},
    ]
    return render(request, "speaking/home.html", {"steps": steps})


def about(request):
    return render(request, "speaking/about.html")
