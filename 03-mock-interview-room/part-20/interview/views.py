from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import AnswerForm, QuestionForm, SignUpForm, StartForm
from .models import Interview, Question, Role
from .services.session import finish_interview, next_answer, start_interview
from .services.stats import dashboard_stats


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
    questions = Question.objects.visible_to(request.user).select_related("role")
    query = request.GET.get("q", "").strip()
    role, level = request.GET.get("role", ""), request.GET.get("level", "")
    if query:
        questions = questions.filter(
            Q(text__icontains=query) | Q(key_points__icontains=query)
        )
    if role.isdecimal():
        questions = questions.filter(role=role)
    if level:
        questions = questions.filter(level=level)
    context = {
        "page": Paginator(questions, 6).get_page(request.GET.get("page")),
        "query": query, "role": role, "level": level,
        "roles": Role.objects.all(), "levels": Question.LEVELS,
    }
    return render(request, "interview/question_list.html", context)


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


@login_required
def interview_start(request):
    form = StartForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        interview = start_interview(request.user, data["role"], data["questions"])
        return go_next(interview)
    context = {"form": form, "heading": "Start an interview", "button": "Start"}
    return render(request, "interview/form.html", context)


def go_next(interview):
    """Opens the next question. After the last one it saves the result and opens it."""
    answer = next_answer(interview)
    if answer:
        return redirect("interview_question", pk=interview.pk, number=answer.number)
    if not interview.finished_at:
        finish_interview(interview)
    return redirect("interview_detail", pk=interview.pk)


@login_required
def interview_question(request, pk, number):
    interview = get_object_or_404(Interview, pk=pk, owner=request.user)
    if interview.finished_at:
        return redirect("interview_detail", pk=interview.pk)  # answers are locked now
    answer = get_object_or_404(interview.answers, number=number)
    form = AnswerForm(request.POST or None, instance=answer)
    if request.method == "POST" and form.is_valid():
        answer = form.save(commit=False)
        answer.answered = True
        answer.save()
        return go_next(interview)
    context = {"form": form, "answer": answer, "total": interview.answers.count()}
    return render(request, "interview/interview_question.html", context)


@login_required
def interview_detail(request, pk):
    interview = get_object_or_404(Interview, pk=pk, owner=request.user)
    if not interview.finished_at:
        return go_next(interview)
    context = {"interview": interview, "result": interview, "answers": interview.answers.all()}
    return render(request, "interview/interview_detail.html", context)


@login_required
def interview_list(request):
    interviews = request.user.interviews.select_related("role")
    page = Paginator(interviews, 10).get_page(request.GET.get("page"))
    return render(request, "interview/interview_list.html", {"page": page})


@login_required
def interview_delete(request, pk):
    interview = get_object_or_404(Interview, pk=pk, owner=request.user)
    if request.method == "POST":
        interview.delete()
        messages.success(request, "Interview deleted.")
        return redirect("interview_list")
    return render(request, "interview/confirm_delete.html", {"object": interview})


@login_required
def dashboard(request):
    return render(request, "interview/dashboard.html", {"stats": dashboard_stats(request.user)})
