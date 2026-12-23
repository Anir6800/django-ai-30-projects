from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import QuestionForm, SignUpForm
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


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("question_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "interview/form.html", context)


def question_list(request):
    questions = Question.objects.visible_to(request.user)
    return render(request, "interview/question_list.html", {"questions": questions})


def question_detail(request, pk):
    question = get_object_or_404(Question.objects.visible_to(request.user), pk=pk)
    return render(request, "interview/question_detail.html", {"question": question})


@login_required
def question_create(request):
    form = QuestionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        question = form.save(commit=False)
        question.owner = request.user
        question.save()
        messages.success(request, "Question added.")
        return redirect("question_detail", pk=question.pk)
    context = {"form": form, "heading": "Add a question"}
    return render(request, "interview/form.html", context)


@login_required
def question_update(request, pk):
    question = get_object_or_404(Question, pk=pk, owner=request.user)
    form = QuestionForm(request.POST or None, instance=question)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Question updated.")
        return redirect("question_detail", pk=question.pk)
    context = {"form": form, "heading": "Edit question"}
    return render(request, "interview/form.html", context)


@login_required
def question_delete(request, pk):
    question = get_object_or_404(Question, pk=pk, owner=request.user)
    if request.method == "POST":
        question.delete()
        messages.success(request, "Question deleted.")
        return redirect("question_list")
    return render(request, "interview/confirm_delete.html", {"object": question})
