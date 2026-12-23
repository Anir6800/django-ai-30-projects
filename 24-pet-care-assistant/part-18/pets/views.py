from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import EmailForm, PetForm, ReminderForm, SignUpForm
from .models import CareLog, Kind, Pet, Reminder, Species
from .services.ai import care_tips
from .services.schedule import complete, group_reminders
from .services.stats import dashboard_stats
from .services.tips import TOPICS, VET_NOTE


def home(request):
    steps = [
        {"title": "Add your pet", "text": "Name, kind, birthday and weight."},
        {"title": "Set reminders", "text": "Once, daily, weekly, monthly or yearly."},
        {"title": "Mark it as done", "text": "The next date is calculated for you."},
    ]
    return render(request, "pets/home.html", {"steps": steps})


def about(request):
    return render(request, "pets/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("pet_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "pets/form.html", context)


def pet_list(request):
    pets = Pet.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    species = request.GET.get("species", "")
    if query:
        pets = pets.filter(
            Q(name__icontains=query) | Q(breed__icontains=query) | Q(notes__icontains=query)
        )
    if species:
        pets = pets.filter(species=species)
    if request.GET.get("mine") and request.user.is_authenticated:
        pets = pets.filter(owner=request.user)
    page = Paginator(pets, 6).get_page(request.GET.get("page"))
    return render(request, "pets/pet_list.html", {
        "page": page, "query": query, "species": species,
        "species_list": Species.choices, "mine": request.GET.get("mine"),
    })


def pet_detail(request, pk):
    pet = get_object_or_404(Pet.objects.visible_to(request.user), pk=pk)
    return render(request, "pets/pet_detail.html", {"pet": pet})


@login_required
def pet_create(request):
    form = PetForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        pet = form.save(commit=False)
        pet.owner = request.user
        pet.save()
        messages.success(request, "Pet added.")
        return redirect("pet_detail", pk=pet.pk)
    context = {"form": form, "heading": "Add a pet"}
    return render(request, "pets/form.html", context)


@login_required
def pet_update(request, pk):
    pet = get_object_or_404(Pet, pk=pk, owner=request.user)
    form = PetForm(request.POST or None, instance=pet)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Pet updated.")
        return redirect("pet_detail", pk=pet.pk)
    context = {"form": form, "heading": "Edit pet"}
    return render(request, "pets/form.html", context)


@login_required
def pet_delete(request, pk):
    pet = get_object_or_404(Pet, pk=pk, owner=request.user)
    if request.method == "POST":
        pet.delete()
        messages.success(request, "Pet deleted.")
        return redirect("pet_list")
    return render(request, "pets/confirm_delete.html", {"object": pet})


@login_required
def reminder_create(request, pk):
    pet = get_object_or_404(Pet, pk=pk, owner=request.user)
    in_one_hour = timezone.localtime() + timedelta(hours=1)
    form = ReminderForm(request.POST or None, initial={"due_at": in_one_hour})
    if request.method == "POST" and form.is_valid():
        reminder = form.save(commit=False)
        reminder.pet = pet
        reminder.save()
        messages.success(request, "Reminder added.")
        return redirect("pet_detail", pk=pet.pk)
    context = {"form": form, "heading": f"Remind me about {pet}"}
    return render(request, "pets/form.html", context)


@login_required
@require_POST
def reminder_delete(request, pk):
    reminder = get_object_or_404(Reminder, pk=pk, pet__owner=request.user)
    reminder.delete()
    messages.success(request, "Reminder deleted.")
    return redirect("pet_detail", pk=reminder.pet_id)


@login_required
def reminder_list(request):
    reminders = Reminder.objects.filter(pet__owner=request.user, done=False).select_related("pet")
    return render(request, "pets/reminder_list.html", {
        "groups": group_reminders(reminders, timezone.now()),
    })


@login_required
@require_POST
def reminder_done(request, pk):
    reminder = get_object_or_404(Reminder, pk=pk, pet__owner=request.user, done=False)
    complete(reminder, timezone.now())
    text = f"Well done! {reminder.title} is finished."
    if not reminder.done:
        text += f" Next time: {timezone.localtime(reminder.due_at):%d %b %Y, %I:%M %p}."
    messages.success(request, text)
    return redirect("reminder_list")


@login_required
def pet_tips(request, pk):
    pet = get_object_or_404(Pet.objects.visible_to(request.user), pk=pk)
    context = {"pet": pet, "topics": TOPICS, "vet_note": VET_NOTE}
    topic = request.POST.get("topic")
    if topic in dict(TOPICS):
        context["tips"], context["source"] = care_tips(pet, topic)
        context["topic"] = topic
    return render(request, "pets/pet_tips.html", context)


@login_required
def history(request):
    logs = CareLog.objects.filter(pet__owner=request.user).select_related("pet")
    kind = request.GET.get("kind", "")
    if kind:
        logs = logs.filter(kind=kind)
    page = Paginator(logs, 10).get_page(request.GET.get("page"))
    return render(request, "pets/history.html", {
        "page": page, "kind": kind, "kinds": Kind.choices,
    })


@login_required
def email_settings(request):
    form = EmailForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Email settings saved.")
        return redirect("reminder_list")
    return render(request, "pets/form.html", {"form": form, "heading": "Email for reminders"})


@login_required
def dashboard(request):
    return render(request, "pets/dashboard.html", {"stats": dashboard_stats(request.user)})
