from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import IdeaForm, InviteForm, ProfileForm, SignUpForm
from .models import Invite, Profile, ProjectIdea
from .services.ai import get_message
from .services.invites import InviteError, answer_invite, send_invite
from .services.matcher import rank_people, score_person, suggest_team
from .services.stats import dashboard_stats


def home(request):
    steps = [
        {"title": "Make your profile", "text": "Skills, interests and free days."},
        {"title": "Add an idea", "text": "Choose the skills it needs."},
        {"title": "Build the team", "text": "See the best matches and invite them."},
    ]
    return render(request, "teams/home.html", {"steps": steps})


def about(request):
    return render(request, "teams/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("idea_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "teams/form.html", context)


def idea_list(request):
    ideas = ProjectIdea.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    topic = request.GET.get("topic", "")
    if query:
        ideas = ideas.filter(
            Q(title__icontains=query)
            | Q(summary__icontains=query)
            | Q(skills__name__icontains=query)
        ).distinct()
    if topic:
        ideas = ideas.filter(topic=topic)
    page = Paginator(ideas, 4).get_page(request.GET.get("page"))
    context = {"page": page, "query": query, "topic": topic, "topics": ProjectIdea.TOPICS}
    return render(request, "teams/idea_list.html", context)


def idea_detail(request, pk):
    idea = get_object_or_404(ProjectIdea.objects.visible_to(request.user), pk=pk)
    return render(request, "teams/idea_detail.html", {"idea": idea})


@login_required
def idea_create(request):
    form = IdeaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        idea = form.save(commit=False)
        idea.owner = request.user
        idea.save()
        form.save_m2m()
        messages.success(request, "Idea added.")
        return redirect("idea_detail", pk=idea.pk)
    context = {"form": form, "heading": "Add a project idea"}
    return render(request, "teams/form.html", context)


@login_required
def idea_update(request, pk):
    idea = get_object_or_404(ProjectIdea, pk=pk, owner=request.user)
    form = IdeaForm(request.POST or None, instance=idea)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Idea updated.")
        return redirect("idea_detail", pk=idea.pk)
    context = {"form": form, "heading": "Edit project idea"}
    return render(request, "teams/form.html", context)


@login_required
def idea_delete(request, pk):
    idea = get_object_or_404(ProjectIdea, pk=pk, owner=request.user)
    if request.method == "POST":
        idea.delete()
        messages.success(request, "Idea deleted.")
        return redirect("idea_list")
    return render(request, "teams/confirm_delete.html", {"object": idea})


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
               "intro": "Your contact stays hidden until you join a team with someone."}
    return render(request, "teams/form.html", context)


@login_required
def profile(request):
    profile = Profile.objects.filter(user=request.user).first()
    if profile is None:
        return redirect("profile_edit")
    return render(request, "teams/profile.html", {"profile": profile})


@login_required
def matches(request, pk):
    idea = get_object_or_404(ProjectIdea, pk=pk, owner=request.user)
    owner = Profile.objects.filter(user=request.user).first()
    if owner is None:
        messages.info(request, "Please make your profile first, so we can compare.")
        return redirect("profile_edit")
    missing = idea.missing_skills()
    people = Profile.objects.filter(is_open=True).exclude(user=request.user)
    people = people.exclude(pk__in=idea.members())
    ranked = rank_people(people.prefetch_related("skills"), owner, missing)
    team, uncovered = suggest_team(ranked, missing)
    context = {"idea": idea, "missing": sorted(missing), "matches": ranked,
               "team": team, "uncovered": uncovered,
               "invited": set(idea.invites.values_list("person_id", flat=True))}
    return render(request, "teams/matches.html", context)


@login_required
def invite(request, pk, profile_pk):
    idea = get_object_or_404(ProjectIdea, pk=pk, owner=request.user)
    owner = get_object_or_404(Profile, user=request.user)
    person = get_object_or_404(Profile.objects.exclude(user=request.user), pk=profile_pk, is_open=True)
    match = score_person(person, owner, idea.missing_skills())
    form, source = InviteForm(request.POST or None), None
    if request.POST.get("action") == "suggest":
        message, source = get_message(idea, match)
        form = InviteForm(initial={"message": message})
    elif request.method == "POST" and form.is_valid():
        try:
            send_invite(idea, person, form.cleaned_data["message"])
            messages.success(request, f"Invite sent to {person.name}.")
        except InviteError as error:
            messages.error(request, str(error))
        return redirect("invite_list")
    context = {"idea": idea, "person": person, "match": match, "form": form, "source": source}
    return render(request, "teams/invite.html", context)


@login_required
def invite_list(request):
    invites = Invite.objects.select_related("idea", "person")
    status = request.GET.get("status", "")
    if status:
        invites = invites.filter(status=status)
    context = {
        "received": invites.filter(person__user=request.user),
        "page": Paginator(invites.filter(idea__owner=request.user), 10).get_page(
            request.GET.get("page")),
        "status": status, "statuses": Invite.STATUSES,
    }
    return render(request, "teams/invite_list.html", context)


@login_required
def invite_answer(request, pk):
    invite = get_object_or_404(Invite, pk=pk, person__user=request.user)
    if request.method == "POST":
        answer_invite(invite, accept=request.POST.get("answer") == "accept")
        messages.success(request, f"Invite {invite.get_status_display().lower()}.")
    return redirect("invite_list")


@login_required
def invite_delete(request, pk):
    invite = get_object_or_404(Invite, pk=pk, idea__owner=request.user)
    if request.method == "POST":
        invite.delete()
        messages.success(request, "Invite removed.")
        return redirect("invite_list")
    return render(request, "teams/confirm_delete.html", {"object": invite})


@login_required
def dashboard(request):
    return render(request, "teams/dashboard.html", {"stats": dashboard_stats(request.user)})
