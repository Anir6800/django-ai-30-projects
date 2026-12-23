from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import DraftForm, RewriteForm, SignUpForm
from .models import TONES, Draft, Rewrite
from .services.counter import count_text
from .services.rewriter import run_rewrite
from .services.stats import dashboard_stats


def home(request):
    steps = [
        {"title": "Write a draft", "text": "An email, a message or a paragraph."},
        {"title": "Choose a tone", "text": "Formal, friendly or simple."},
        {"title": "See every change", "text": "Old words are red, new words green."},
    ]
    return render(request, "writer/home.html", {"steps": steps})


def about(request):
    return render(request, "writer/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("draft_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "writer/form.html", context)


def draft_list(request):
    drafts = Draft.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    if query:
        drafts = drafts.filter(
            Q(title__icontains=query) | Q(text__icontains=query)
        )
    page = Paginator(drafts, 4).get_page(request.GET.get("page"))
    context = {"page": page, "query": query}
    return render(request, "writer/draft_list.html", context)


def draft_detail(request, pk):
    draft = get_object_or_404(Draft.objects.visible_to(request.user), pk=pk)
    context = {"draft": draft, "count": count_text(draft.text)}
    return render(request, "writer/draft_detail.html", context)


@login_required
def draft_create(request):
    form = DraftForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        draft = form.save(commit=False)
        draft.owner = request.user
        draft.save()
        messages.success(request, "Draft added.")
        return redirect("draft_detail", pk=draft.pk)
    context = {"form": form, "heading": "Add a draft"}
    return render(request, "writer/draft_form.html", context)


@login_required
def draft_update(request, pk):
    draft = get_object_or_404(Draft, pk=pk, owner=request.user)
    form = DraftForm(request.POST or None, instance=draft)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Draft updated.")
        return redirect("draft_detail", pk=draft.pk)
    context = {"form": form, "heading": "Edit draft"}
    return render(request, "writer/draft_form.html", context)


@login_required
def draft_delete(request, pk):
    draft = get_object_or_404(Draft, pk=pk, owner=request.user)
    if request.method == "POST":
        draft.delete()
        messages.success(request, "Draft deleted.")
        return redirect("draft_list")
    return render(request, "writer/confirm_delete.html", {"object": draft})


@login_required
def rewrite_draft(request):
    form = RewriteForm(request.POST or None, user=request.user, initial=request.GET)
    if request.method == "POST" and form.is_valid():
        rewrite = run_rewrite(request.user, form.cleaned_data["draft"])
        return redirect("rewrite_detail", pk=rewrite.pk)
    return render(request, "writer/rewrite.html", {"form": form})


@login_required
def rewrite_list(request):
    rewrites = request.user.rewrites.select_related("draft")
    tone = request.GET.get("tone", "")
    if tone in dict(TONES):
        rewrites = rewrites.filter(tone=tone)
    page = Paginator(rewrites, 10).get_page(request.GET.get("page"))
    context = {"page": page, "tone": tone}
    return render(request, "writer/rewrite_list.html", context)


@login_required
def rewrite_detail(request, pk):
    rewrite = get_object_or_404(Rewrite, pk=pk, owner=request.user)
    return render(request, "writer/rewrite_detail.html", {"result": rewrite})


@login_required
def rewrite_delete(request, pk):
    rewrite = get_object_or_404(Rewrite, pk=pk, owner=request.user)
    if request.method == "POST":
        rewrite.delete()
        messages.success(request, "Rewrite deleted.")
        return redirect("rewrite_list")
    return render(request, "writer/confirm_delete.html", {"object": rewrite})


@login_required
def dashboard(request):
    return render(request, "writer/dashboard.html", {"stats": dashboard_stats(request.user)})
