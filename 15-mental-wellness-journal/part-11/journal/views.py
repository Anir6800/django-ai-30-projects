from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EntryForm, SignUpForm
from .models import Entry


def home(request):
    steps = [
        {"title": "Check in", "text": "Choose your mood and write a few lines."},
        {"title": "Keep it private", "text": "Only you can open it. A PIN is optional."},
        {"title": "Notice patterns", "text": "See which words appear on better days."},
    ]
    return render(request, "journal/home.html", {"steps": steps})


def about(request):
    return render(request, "journal/about.html")


def help_page(request):
    return render(request, "journal/help.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("entry_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "journal/form.html", context)


def entry_list(request):
    entries = Entry.objects.visible_to(request.user)
    return render(request, "journal/entry_list.html", {"entries": entries})


def entry_detail(request, pk):
    entry = get_object_or_404(Entry.objects.visible_to(request.user), pk=pk)
    return render(request, "journal/entry_detail.html", {"entry": entry})


@login_required
def entry_create(request):
    form = EntryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        entry = form.save(commit=False)
        entry.owner = request.user
        entry.save()
        messages.success(request, "Entry added.")
        return redirect("entry_detail", pk=entry.pk)
    context = {"form": form, "heading": "Add an entry"}
    return render(request, "journal/form.html", context)


@login_required
def entry_update(request, pk):
    entry = get_object_or_404(Entry, pk=pk, owner=request.user)
    form = EntryForm(request.POST or None, instance=entry)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Entry updated.")
        return redirect("entry_detail", pk=entry.pk)
    context = {"form": form, "heading": "Edit entry"}
    return render(request, "journal/form.html", context)


@login_required
def entry_delete(request, pk):
    entry = get_object_or_404(Entry, pk=pk, owner=request.user)
    if request.method == "POST":
        entry.delete()
        messages.success(request, "Entry deleted.")
        return redirect("entry_list")
    return render(request, "journal/confirm_delete.html", {"object": entry})
