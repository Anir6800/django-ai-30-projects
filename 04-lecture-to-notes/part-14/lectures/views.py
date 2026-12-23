from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import AudioForm, LectureForm, SignUpForm
from .models import Lecture
from .services.ai import get_notes, get_transcript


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
    lectures = Lecture.objects.visible_to(request.user)
    return render(request, "lectures/lecture_list.html", {"lectures": lectures})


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
def lecture_notes(request, pk):
    lecture = get_object_or_404(Lecture.objects.visible_to(request.user), pk=pk)
    if not lecture.transcript:
        messages.error(request, "Add a transcript first.")
        return redirect("lecture_detail", pk=lecture.pk)
    notes, source = get_notes(lecture.transcript)
    context = {"lecture": lecture, "notes": {**notes, "source": source}}
    return render(request, "lectures/lecture_notes.html", context)


@login_required
@require_POST
def lecture_transcribe(request, pk):
    lecture = get_object_or_404(Lecture, pk=pk, owner=request.user)
    if lecture.audio and not lecture.transcript:
        lecture.transcript, lecture.transcript_source = get_transcript(lecture.audio)
        lecture.save()
    return redirect("lecture_detail", pk=lecture.pk)
