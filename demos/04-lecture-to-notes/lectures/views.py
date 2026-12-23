from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import AudioForm, LectureForm, SignUpForm
from .models import Lecture, NoteSet, Subject
from .services.ai import get_transcript
from .services.stats import dashboard_stats
from .services.study import check_quiz, create_notes


def home(request):
    steps = [
        {"title": "Add a lecture", "text": "Audio file or pasted text."},
        {"title": "Make notes", "text": "Summary and clear headings."},
        {"title": "Take the quiz", "text": "Check what you remember."},
    ]
    return render(request, "lectures/home.html", {"steps": steps})


def about(request):
    return render(request, "lectures/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("lecture_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "lectures/form.html", context)


def lecture_list(request):
    lectures = Lecture.objects.visible_to(request.user).select_related("subject")
    query = request.GET.get("q", "").strip()
    subject = request.GET.get("subject", "")
    if query:
        lectures = lectures.filter(Q(title__icontains=query) | Q(transcript__icontains=query))
    if subject.isdecimal():
        lectures = lectures.filter(subject=subject)
    context = {
        "page": Paginator(lectures, 4).get_page(request.GET.get("page")),
        "query": query, "subject": subject, "subjects": Subject.objects.all(),
    }
    return render(request, "lectures/lecture_list.html", context)


def lecture_detail(request, pk):
    lecture = get_object_or_404(Lecture.objects.visible_to(request.user), pk=pk)
    return render(request, "lectures/lecture_detail.html", {"lecture": lecture})


@login_required
def lecture_create(request):
    form = LectureForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        lecture = form.save(commit=False)
        lecture.owner = request.user
        lecture.save()
        messages.success(request, "Lecture added.")
        return redirect("lecture_detail", pk=lecture.pk)
    context = {"form": form, "heading": "Add a lecture"}
    return render(request, "lectures/form.html", context)


@login_required
def lecture_update(request, pk):
    lecture = get_object_or_404(Lecture, pk=pk, owner=request.user)
    form = LectureForm(request.POST or None, instance=lecture)
    if request.method == "POST" and form.is_valid():
        if "transcript" in form.changed_data:
            form.instance.transcript_source = "typed"
        form.save()
        messages.success(request, "Lecture updated.")
        return redirect("lecture_detail", pk=lecture.pk)
    context = {"form": form, "heading": "Edit lecture"}
    return render(request, "lectures/form.html", context)


@login_required
def lecture_delete(request, pk):
    lecture = get_object_or_404(Lecture, pk=pk, owner=request.user)
    if request.method == "POST":
        if lecture.audio:
            lecture.audio.delete(save=False)  # remove the file from the disk too
        lecture.delete()
        messages.success(request, "Lecture deleted.")
        return redirect("lecture_list")
    return render(request, "lectures/confirm_delete.html", {"object": lecture})


@login_required
def lecture_upload(request):
    form = AudioForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        lecture = form.save(commit=False)
        lecture.owner = request.user
        lecture.save()
        messages.success(request, "Audio uploaded.")
        return redirect("lecture_detail", pk=lecture.pk)
    context = {
        "form": form, "heading": "Upload lecture audio", "button": "Upload",
        "note": "Record a lecture only when the teacher allows it.",
    }
    return render(request, "lectures/form.html", context)


@login_required
def lecture_audio(request, pk):
    """Sends the audio file, but only to its owner."""
    lecture = get_object_or_404(Lecture, pk=pk, owner=request.user)
    if not lecture.audio:
        raise Http404
    return FileResponse(lecture.audio.open("rb"))


@login_required
@require_POST
def lecture_notes(request, pk):
    lecture = get_object_or_404(Lecture.objects.visible_to(request.user), pk=pk)
    if not lecture.transcript:
        messages.error(request, "Add a transcript first.")
        return redirect("lecture_detail", pk=lecture.pk)
    notes = create_notes(request.user, lecture)
    return redirect("notes_detail", pk=notes.pk)


@login_required
@require_POST
def lecture_transcribe(request, pk):
    lecture = get_object_or_404(Lecture, pk=pk, owner=request.user)
    if lecture.audio and not lecture.transcript:
        lecture.transcript, lecture.transcript_source = get_transcript(lecture.audio)
        lecture.save()
    return redirect("lecture_detail", pk=lecture.pk)


@login_required
def notes_list(request):
    notes = request.user.notes.select_related("lecture__subject").prefetch_related("results")
    query = request.GET.get("q", "").strip()
    if query:
        notes = notes.filter(lecture__title__icontains=query)
    page = Paginator(notes, 10).get_page(request.GET.get("page"))
    return render(request, "lectures/notes_list.html", {"page": page, "query": query})


@login_required
def notes_detail(request, pk):
    notes = get_object_or_404(NoteSet, pk=pk, owner=request.user)
    if request.method == "POST":
        count = len(notes.questions)
        answers = [request.POST.get(f"q{i}", "")[:200] for i in range(count)]
        result = check_quiz(notes, answers)
        messages.success(request, f"Quiz saved. Your score is {result.score}%.")
        return redirect("notes_detail", pk=notes.pk)
    result = None if "again" in request.GET else notes.results.first()
    checked = zip(notes.questions, result.answers) if result else []
    context = {"notes": notes, "result": result, "checked": checked}
    return render(request, "lectures/notes_detail.html", context)


@login_required
def notes_delete(request, pk):
    notes = get_object_or_404(NoteSet, pk=pk, owner=request.user)
    if request.method == "POST":
        notes.delete()
        messages.success(request, "Notes deleted.")
        return redirect("notes_list")
    return render(request, "lectures/confirm_delete.html", {"object": notes})


@login_required
def dashboard(request):
    return render(request, "lectures/dashboard.html", {"stats": dashboard_stats(request.user)})
