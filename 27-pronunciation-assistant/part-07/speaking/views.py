from django.shortcuts import get_object_or_404, render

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
