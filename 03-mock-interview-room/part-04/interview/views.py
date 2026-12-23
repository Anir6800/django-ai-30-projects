from django.shortcuts import render


def home(request):
    steps = [
        {"title": "Choose a role", "text": "Python, web, data or HR."},
        {"title": "Answer 5 questions", "text": "Speak or type your answer."},
        {"title": "See your score", "text": "Get missed points and tips."},
    ]
    return render(request, "interview/home.html", {"steps": steps})


def about(request):
    return render(request, "interview/about.html")
