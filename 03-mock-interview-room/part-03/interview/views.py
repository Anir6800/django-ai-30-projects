from django.shortcuts import render


def home(request):
    steps = ["Choose a role", "Answer 5 questions", "See your score and tips"]
    return render(request, "interview/home.html", {"steps": steps})


def about(request):
    return render(request, "interview/about.html")
