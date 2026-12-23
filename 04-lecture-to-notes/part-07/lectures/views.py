from django.shortcuts import get_object_or_404, render

from .models import Lecture


def home(request):
    steps = [
        {"title": "Add a lecture", "text": "Audio file or pasted text."},
        {"title": "Make notes", "text": "Summary and clear headings."},
        {"title": "Take the quiz", "text": "Check what you remember."},
    ]
    return render(request, "lectures/home.html", {"steps": steps})


def about(request):
    return render(request, "lectures/about.html")


def lecture_list(request):
    lectures = Lecture.objects.all()
    return render(request, "lectures/lecture_list.html", {"lectures": lectures})


def lecture_detail(request, pk):
    lecture = get_object_or_404(Lecture, pk=pk)
    return render(request, "lectures/lecture_detail.html", {"lecture": lecture})
