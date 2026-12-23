from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PhraseForm, PracticeForm, SignUpForm
from .models import Attempt, Language, Phrase
from .services.practice import save_attempt
from .services.stats import dashboard_stats


def home(request):
    steps = [
        {"title": "Choose a phrase", "text": "English, Hindi, French or Spanish."},
        {"title": "Listen and speak", "text": "Use the microphone or type."},
        {"title": "See your words", "text": "Correct, close and missed words."},
    ]
    return render(request, "speaking/home.html", {"steps": steps})


def about(request):
    return render(request, "speaking/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("phrase_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "speaking/form.html", context)


def phrase_list(request):
    phrases = Phrase.objects.visible_to(request.user).select_related("language")
    query = request.GET.get("q", "").strip()
    language, level = request.GET.get("language", ""), request.GET.get("level", "")
    if query:
        phrases = phrases.filter(Q(text__icontains=query) | Q(meaning__icontains=query))
    if language.isdecimal():
        phrases = phrases.filter(language=language)
    if level:
        phrases = phrases.filter(level=level)
    context = {
        "page": Paginator(phrases, 6).get_page(request.GET.get("page")),
        "query": query, "language": language, "level": level,
        "languages": Language.objects.all(), "levels": Phrase.LEVELS,
    }
    return render(request, "speaking/phrase_list.html", context)


def phrase_detail(request, pk):
    phrase = get_object_or_404(Phrase.objects.visible_to(request.user), pk=pk)
    return render(request, "speaking/phrase_detail.html", {"phrase": phrase})


@login_required
def phrase_create(request):
    form = PhraseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        phrase = form.save(commit=False)
        phrase.owner = request.user
        phrase.save()
        messages.success(request, "Phrase added.")
        return redirect("phrase_detail", pk=phrase.pk)
    context = {"form": form, "heading": "Add a phrase"}
    return render(request, "speaking/form.html", context)


@login_required
def phrase_update(request, pk):
    phrase = get_object_or_404(Phrase, pk=pk, owner=request.user)
    form = PhraseForm(request.POST or None, instance=phrase)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Phrase updated.")
        return redirect("phrase_detail", pk=phrase.pk)
    context = {"form": form, "heading": "Edit phrase"}
    return render(request, "speaking/form.html", context)


@login_required
def phrase_delete(request, pk):
    phrase = get_object_or_404(Phrase, pk=pk, owner=request.user)
    if request.method == "POST":
        phrase.delete()
        messages.success(request, "Phrase deleted.")
        return redirect("phrase_list")
    return render(request, "speaking/confirm_delete.html", {"object": phrase})


@login_required
def phrase_practice(request, pk):
    phrase = get_object_or_404(Phrase.objects.visible_to(request.user), pk=pk)
    form = PracticeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        attempt = save_attempt(request.user, phrase, **form.cleaned_data)
        return redirect("attempt_detail", pk=attempt.pk)
    return render(request, "speaking/practice.html", {"phrase": phrase, "form": form})


@login_required
def attempt_list(request):
    attempts = request.user.attempts.select_related("phrase__language")
    result = request.GET.get("result", "")
    if result == "practise":
        attempts = attempts.filter(score__lt=80)
    elif result == "good":
        attempts = attempts.filter(score__gte=80)
    page = Paginator(attempts, 10).get_page(request.GET.get("page"))
    return render(request, "speaking/attempt_list.html", {"page": page, "result": result})


@login_required
def attempt_detail(request, pk):
    attempt = get_object_or_404(Attempt, pk=pk, owner=request.user)
    context = {"result": attempt, "phrase": attempt.phrase}
    return render(request, "speaking/attempt_detail.html", context)


@login_required
def attempt_delete(request, pk):
    attempt = get_object_or_404(Attempt, pk=pk, owner=request.user)
    if request.method == "POST":
        attempt.delete()
        messages.success(request, "Attempt deleted.")
        return redirect("attempt_list")
    return render(request, "speaking/confirm_delete.html", {"object": attempt})


@login_required
def dashboard(request):
    return render(request, "speaking/dashboard.html", {"stats": dashboard_stats(request.user)})
