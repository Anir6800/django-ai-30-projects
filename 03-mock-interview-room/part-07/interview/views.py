from django.shortcuts import get_object_or_404, render

from .models import Question


def home(request):
    steps = [
        {"title": "Choose a role", "text": "Python, web, data or HR."},
        {"title": "Answer 5 questions", "text": "Speak or type your answer."},
        {"title": "See your score", "text": "Get missed points and tips."},
    ]
    return render(request, "interview/home.html", {"steps": steps})


def about(request):
    return render(request, "interview/about.html")


def question_list(request):
    questions = Question.objects.all()
    return render(request, "interview/question_list.html", {"questions": questions})


def question_detail(request, pk):
    question = get_object_or_404(Question, pk=pk)
    return render(request, "interview/question_detail.html", {"question": question})
