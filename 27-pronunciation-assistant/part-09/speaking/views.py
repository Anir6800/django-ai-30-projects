from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PhraseForm
from .models import Phrase


def home(request):
    steps = [
        {"title": "Choose a phrase", "text": "English, Hindi, French or Spanish."},
        {"title": "Listen and speak", "text": "Use the microphone or type."},
        {"title": "See your words", "text": "Correct, close and missed words."},
    ]
    return render(request, "speaking/home.html", {"steps": steps})


def about(request):
    return render(request, "speaking/about.html")


def phrase_list(request):
    phrases = Phrase.objects.all()
    return render(request, "speaking/phrase_list.html", {"phrases": phrases})


def phrase_detail(request, pk):
    phrase = get_object_or_404(Phrase, pk=pk)
    return render(request, "speaking/phrase_detail.html", {"phrase": phrase})


def phrase_create(request):
    form = PhraseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        phrase = form.save()
        messages.success(request, "Phrase added.")
        return redirect("phrase_detail", pk=phrase.pk)
    context = {"form": form, "heading": "Add a phrase"}
    return render(request, "speaking/form.html", context)


def phrase_update(request, pk):
    phrase = get_object_or_404(Phrase, pk=pk)
    form = PhraseForm(request.POST or None, instance=phrase)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Phrase updated.")
        return redirect("phrase_detail", pk=phrase.pk)
    context = {"form": form, "heading": "Edit phrase"}
    return render(request, "speaking/form.html", context)


def phrase_delete(request, pk):
    phrase = get_object_or_404(Phrase, pk=pk)
    if request.method == "POST":
        phrase.delete()
        messages.success(request, "Phrase deleted.")
        return redirect("phrase_list")
    return render(request, "speaking/confirm_delete.html", {"object": phrase})
