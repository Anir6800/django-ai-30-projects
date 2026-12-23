from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import MessageForm, ProfileForm, SignUpForm, SkillForm
from .models import ExchangeRequest, Profile, Skill
from .services.ai import get_message
from .services.matcher import find_matches, score_person
from .services.requests import RequestError, change_status, requests_of, send_request
from .services.stats import dashboard_stats


def home(request):
    steps = [
        {"title": "List your skills", "text": "What you teach and what you want."},
        {"title": "Find a partner", "text": "See who can swap both ways."},
        {"title": "Start to learn", "text": "Send a request and plan it in the chat."},
    ]
    return render(request, "exchange/home.html", {"steps": steps})


def about(request):
    return render(request, "exchange/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("skill_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "exchange/form.html", context)


def skill_list(request):
    skills = Skill.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    if query:
        skills = skills.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if category:
        skills = skills.filter(category=category)
    page = Paginator(skills, 6).get_page(request.GET.get("page"))
    context = {"page": page, "query": query, "category": category,
               "categories": Skill.CATEGORIES}
    return render(request, "exchange/skill_list.html", context)


def skill_detail(request, pk):
    skill = get_object_or_404(Skill.objects.visible_to(request.user), pk=pk)
    return render(request, "exchange/skill_detail.html", {"skill": skill})


@login_required
def skill_create(request):
    form = SkillForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        skill = form.save(commit=False)
        skill.owner = request.user
        skill.save()
        messages.success(request, "Skill added. A teacher will check it soon.")
        return redirect("skill_detail", pk=skill.pk)
    context = {"form": form, "heading": "Add a skill"}
    return render(request, "exchange/form.html", context)


@login_required
def skill_update(request, pk):
    skill = get_object_or_404(Skill, pk=pk, owner=request.user, is_approved=False)
    form = SkillForm(request.POST or None, instance=skill)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Skill updated.")
        return redirect("skill_detail", pk=skill.pk)
    context = {"form": form, "heading": "Edit skill"}
    return render(request, "exchange/form.html", context)


@login_required
def skill_delete(request, pk):
    skill = get_object_or_404(Skill, pk=pk, owner=request.user, is_approved=False)
    if request.method == "POST":
        skill.delete()
        messages.success(request, "Skill deleted.")
        return redirect("skill_list")
    return render(request, "exchange/confirm_delete.html", {"object": skill})


@login_required
def profile_edit(request):
    profile = Profile.objects.filter(user=request.user).first()
    form = ProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        profile = form.save(commit=False)
        profile.user = request.user
        profile.save()
        form.save_m2m()
        messages.success(request, "Profile saved.")
        return redirect("profile")
    context = {"form": form, "heading": "My profile",
               "intro": "Tick what you can teach and what you want to learn."}
    return render(request, "exchange/form.html", context)


@login_required
def profile(request):
    profile = Profile.objects.filter(user=request.user).first()
    if profile is None:
        return redirect("profile_edit")
    return render(request, "exchange/profile.html", {"profile": profile})


def open_people(user):
    """Profiles that other students agreed to show."""
    people = Profile.objects.filter(is_open=True).exclude(user=user)
    return people.prefetch_related("teaches", "learns")


@login_required
def match_list(request):
    me = Profile.objects.filter(user=request.user).first()
    if me is None:
        messages.info(request, "Please make your profile first, so we can compare.")
        return redirect("profile_edit")
    matches = find_matches(me, open_people(request.user))
    return render(request, "exchange/match_list.html", {"me": me, "matches": matches})


@login_required
def request_create(request, pk):
    me = get_object_or_404(Profile, user=request.user)
    person = get_object_or_404(open_people(request.user), pk=pk)
    match = score_person(me, person)
    form, source = MessageForm(request.POST or None), None
    if request.POST.get("action") == "suggest":
        text, source = get_message(match)
        form = MessageForm(initial={"text": text})
    elif request.method == "POST" and form.is_valid():
        try:
            exchange = send_request(me, person, form.cleaned_data["text"])
            messages.success(request, f"Request sent to {person.name}.")
            return redirect("request_detail", pk=exchange.pk)
        except RequestError as error:
            messages.error(request, str(error))
    context = {"person": person, "match": match, "form": form, "source": source}
    return render(request, "exchange/request_form.html", context)


@login_required
def request_list(request):
    requests = requests_of(request.user)
    status = request.GET.get("status", "")
    if status:
        requests = requests.filter(status=status)
    page = Paginator(requests, 10).get_page(request.GET.get("page"))
    context = {"page": page, "status": status, "statuses": ExchangeRequest.STATUSES}
    return render(request, "exchange/request_list.html", context)


@login_required
def request_detail(request, pk):
    exchange = get_object_or_404(requests_of(request.user), pk=pk)
    form = MessageForm(request.POST or None)
    if request.method == "POST" and exchange.status == "accepted" and form.is_valid():
        message = form.save(commit=False)
        message.exchange = exchange
        message.author = request.user.profile
        message.save()
        return redirect("request_detail", pk=exchange.pk)
    context = {"exchange": exchange, "form": form,
               "chat": list(exchange.messages.select_related("author"))}
    return render(request, "exchange/request_detail.html", context)


@login_required
def request_status(request, pk):
    exchange = get_object_or_404(requests_of(request.user), pk=pk)
    if request.method == "POST":
        try:
            change_status(exchange, request.user, request.POST.get("action"))
            messages.success(request, f"Request {exchange.get_status_display().lower()}.")
        except RequestError as error:
            messages.error(request, str(error))
    return redirect("request_detail", pk=exchange.pk)


@login_required
def new_messages(request, pk):
    """The chat page asks this address for messages that are newer than ?after=ID."""
    exchange = get_object_or_404(requests_of(request.user), pk=pk)
    after = request.GET.get("after", "0")
    after = int(after) if after.isdecimal() and len(after) < 12 else 0
    found = exchange.messages.filter(pk__gt=after).select_related("author")
    data = [
        {"id": m.pk, "author": m.author.name, "text": m.text,
         "mine": m.author.user_id == request.user.pk}
        for m in found
    ]
    return JsonResponse({"messages": data, "status": exchange.status})


@login_required
def dashboard(request):
    me = Profile.objects.filter(user=request.user).first()
    stats = dashboard_stats(request.user, me) if me else None
    return render(request, "exchange/dashboard.html", {"stats": stats})
