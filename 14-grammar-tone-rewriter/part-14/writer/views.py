from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import DraftForm, RewriteForm, SignUpForm
from .models import Draft
from .services.ai import rewrite_text
from .services.counter import count_text
from .services.diff import compare_words
from .services.grammar import fix_grammar
from .services.tone import change_tone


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
    context = {"drafts": Draft.objects.visible_to(request.user)}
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
    context = {"form": form}
    if request.method == "POST" and form.is_valid():
        draft = form.cleaned_data["draft"]
        fixed, changes = fix_grammar(draft.text)
        demo_text, tone_changes = change_tone(fixed, draft.tone)
        text, source = rewrite_text(draft.text, draft.tone, demo_text)
        context["result"] = {
            "draft": draft, "text": text, "source": source, "changes": changes + tone_changes,
            "pieces": compare_words(draft.text, text),
        }
    return render(request, "writer/rewrite.html", context)
