from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import (
    EntryForm, FilterForm, PasswordForm, PinForm, ReflectForm, SignUpForm, UnlockForm,
)
from .models import Activity, Entry, JournalLock
from .services.ai import HelpFirst, ai_ready
from .services.data import delete_data, export_data, save_reflection
from .services.lock import MAX_TRIES, close_journal, find_lock, open_journal, private_page
from .services.patterns import average, compare_weeks, find_words
from .services.safety import needs_help
from .services.stats import dashboard_stats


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


@private_page
def entry_list(request):
    form = FilterForm(request.GET)
    entries = form.apply(Entry.objects.visible_to(request.user))
    page = Paginator(entries, 5).get_page(request.GET.get("page"))
    return render(request, "journal/entry_list.html", {"page": page, "form": form})


@private_page
def entry_detail(request, pk):
    entry = get_object_or_404(Entry.objects.visible_to(request.user), pk=pk)
    context = {"entry": entry, "needs_help": needs_help(entry.text)}
    if not context["needs_help"]:
        context["activities"] = Activity.objects.filter(
            lowest_mood__lte=entry.mood, highest_mood__gte=entry.mood)[:3]
    return render(request, "journal/entry_detail.html", context)


@login_required
@private_page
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
@private_page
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
@private_page
def entry_delete(request, pk):
    entry = get_object_or_404(Entry, pk=pk, owner=request.user)
    if request.method == "POST":
        entry.delete()
        messages.success(request, "Entry deleted.")
        return redirect("entry_list")
    return render(request, "journal/confirm_delete.html", {"object": entry})


@login_required
@private_page
def privacy(request):
    lock = find_lock(request.user)
    form = PinForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        lock = lock or JournalLock(user=request.user)
        lock.set_pin(form.cleaned_data["pin"])
        lock.save()
        open_journal(request, lock)
        messages.success(request, "Your PIN is set.")
        return redirect("privacy")
    return render(request, "journal/privacy.html", {"form": form, "lock": lock})


@login_required
def unlock(request):
    lock = find_lock(request.user)
    if lock is None:
        return redirect("entry_list")
    form = UnlockForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        if lock.pin_is_right(form.cleaned_data["pin"]):
            lock.wrong_tries = 0
            lock.save()
            open_journal(request, lock)
            return redirect("entry_list")
        lock.wrong_tries += 1
        lock.save()
        if lock.wrong_tries >= MAX_TRIES:
            lock.wrong_tries = 0
            lock.save()
            logout(request)
            messages.error(request, "Too many wrong PINs. Please log in again.")
            return redirect("login")
        form.add_error("pin", "This PIN is not correct.")
    return render(request, "journal/unlock.html", {"form": form})


@login_required
def lock_now(request):
    if request.method == "POST":
        close_journal(request)
        return redirect("unlock")
    return redirect("entry_list")


@login_required
def remove_pin(request):
    """Also used when the PIN is forgotten, so it asks for the account password."""
    form = PasswordForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        JournalLock.objects.filter(user=request.user).delete()
        messages.success(request, "The PIN is removed.")
        return redirect("privacy")
    context = {"form": form, "heading": "Remove the PIN", "button": "Remove PIN"}
    return render(request, "journal/form.html", context)


@login_required
@private_page
def patterns(request):
    entries = list(request.user.entries.all())
    better, harder = find_words(entries)
    context = {
        "count": len(entries),
        "average": average(entry.mood for entry in entries),
        "weeks": compare_weeks(entries, timezone.localdate()),
        "better": better, "harder": harder,
    }
    return render(request, "journal/patterns.html", context)


@login_required
@private_page
def reflect(request, pk):
    entry = get_object_or_404(Entry, pk=pk, owner=request.user)
    if needs_help(entry.text):
        return redirect("entry_detail", pk=entry.pk)  # this page shows the help contacts
    context = {"entry": entry, "ai_ready": ai_ready()}
    form = ReflectForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            save_reflection(entry, allow_ai=form.cleaned_data["allow_ai"])
        except HelpFirst:
            pass  # the entry page shows the help contacts
        return redirect("entry_detail", pk=entry.pk)
    return render(request, "journal/reflect.html", context)


@login_required
@private_page
def export(request):
    response = JsonResponse(export_data(request.user), json_dumps_params={"indent": 2})
    response["Content-Disposition"] = 'attachment; filename="my-journal.json"'
    return response


@login_required
@private_page
def delete_all(request):
    form = PasswordForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        count = delete_data(request.user)
        messages.success(request, f"Everything is deleted ({count} entries). Your login still works.")
        return redirect("privacy")
    context = {"form": form, "heading": "Delete all my journal data", "button": "Delete everything",
               "intro": "All entries, reflections and the PIN will be deleted. This cannot be undone."}
    return render(request, "journal/form.html", context)


@login_required
@private_page
def dashboard(request):
    stats = dashboard_stats(request.user, timezone.localdate())
    return render(request, "journal/dashboard.html", {"stats": stats})
