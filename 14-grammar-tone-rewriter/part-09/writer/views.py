from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import DraftForm
from .models import Draft


def home(request):
    steps = [
        {"title": "Write a draft", "text": "An email, a message or a paragraph."},
        {"title": "Choose a tone", "text": "Formal, friendly or simple."},
        {"title": "See every change", "text": "Old words are red, new words green."},
    ]
    return render(request, "writer/home.html", {"steps": steps})


def about(request):
    return render(request, "writer/about.html")


def draft_list(request):
    context = {"drafts": Draft.objects.all()}
    return render(request, "writer/draft_list.html", context)


def draft_detail(request, pk):
    draft = get_object_or_404(Draft, pk=pk)
    return render(request, "writer/draft_detail.html", {"draft": draft})


def draft_create(request):
    form = DraftForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        draft = form.save()
        messages.success(request, "Draft added.")
        return redirect("draft_detail", pk=draft.pk)
    context = {"form": form, "heading": "Add a draft"}
    return render(request, "writer/form.html", context)


def draft_update(request, pk):
    draft = get_object_or_404(Draft, pk=pk)
    form = DraftForm(request.POST or None, instance=draft)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Draft updated.")
        return redirect("draft_detail", pk=draft.pk)
    context = {"form": form, "heading": "Edit draft"}
    return render(request, "writer/form.html", context)


def draft_delete(request, pk):
    draft = get_object_or_404(Draft, pk=pk)
    if request.method == "POST":
        draft.delete()
        messages.success(request, "Draft deleted.")
        return redirect("draft_list")
    return render(request, "writer/confirm_delete.html", {"object": draft})
