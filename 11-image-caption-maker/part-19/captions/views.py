from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import PostForm, SignUpForm
from .models import MOODS, Post, Suggestion
from .services.stats import dashboard_stats
from .services.suggestions import make_suggestion, use_caption


def home(request):
    steps = [
        {"title": "Upload your photo", "text": "JPG, PNG or WEBP."},
        {"title": "Choose a topic and mood", "text": "Happy, calm, funny or proud."},
        {"title": "Copy your caption", "text": "Three captions and hashtags."},
    ]
    return render(request, "captions/home.html", {"steps": steps})


def about(request):
    return render(request, "captions/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("post_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "captions/form.html", context)


def post_list(request):
    posts = Post.objects.visible_to(request.user).select_related("topic")
    query = request.GET.get("q", "").strip()
    mood = request.GET.get("mood", "")
    if query:
        posts = posts.filter(
            Q(title__icontains=query)
            | Q(caption__icontains=query)
            | Q(hashtags__icontains=query)
            | Q(topic__name__icontains=query)
        )
    if mood:
        posts = posts.filter(mood=mood)
    page = Paginator(posts, 6).get_page(request.GET.get("page"))
    context = {"page": page, "query": query, "mood": mood, "moods": MOODS}
    return render(request, "captions/post_list.html", context)


def post_detail(request, pk):
    post = get_object_or_404(Post.objects.visible_to(request.user), pk=pk)
    return render(request, "captions/post_detail.html", {"post": post})


@login_required
def post_create(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        post = form.save(commit=False)
        post.owner = request.user
        post.save()
        messages.success(request, "Post added.")
        return redirect("post_detail", pk=post.pk)
    context = {"form": form, "heading": "Add a post"}
    return render(request, "captions/form.html", context)


@login_required
def post_update(request, pk):
    post = get_object_or_404(Post, pk=pk, owner=request.user)
    old_photo = post.photo.name
    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if request.method == "POST" and form.is_valid():
        form.save()
        if old_photo and old_photo != post.photo.name:
            post.photo.storage.delete(old_photo)  # remove the replaced file
        messages.success(request, "Post updated.")
        return redirect("post_detail", pk=post.pk)
    context = {"form": form, "heading": "Edit post"}
    return render(request, "captions/form.html", context)


@login_required
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk, owner=request.user)
    if request.method == "POST":
        if post.photo:
            post.photo.delete(save=False)  # remove the file from the disk too
        post.delete()
        messages.success(request, "Post deleted.")
        return redirect("post_list")
    return render(request, "captions/confirm_delete.html", {"object": post})


def send_photo(photo):
    """Sends a saved photo to the browser."""
    try:
        return FileResponse(photo.open("rb"), content_type="image/jpeg")
    except (FileNotFoundError, ValueError):  # the file is missing or was never added
        raise Http404


def post_photo(request, pk):
    return send_photo(get_object_or_404(Post.objects.visible_to(request.user), pk=pk).photo)


@login_required
@require_POST
def post_suggest(request, pk):
    post = get_object_or_404(Post, pk=pk, owner=request.user)
    if not post.photo:
        messages.error(request, "Add a photo first.")
        return redirect("post_update", pk=post.pk)
    suggestion = make_suggestion(post)
    return redirect("suggestion_detail", pk=suggestion.pk)


@login_required
def suggestion_list(request):
    suggestions = Suggestion.objects.filter(post__owner=request.user).select_related("post")
    mood = request.GET.get("mood", "")
    if mood:
        suggestions = suggestions.filter(mood=mood)
    page = Paginator(suggestions, 10).get_page(request.GET.get("page"))
    context = {"page": page, "mood": mood, "moods": MOODS}
    return render(request, "captions/suggestion_list.html", context)


@login_required
def suggestion_detail(request, pk):
    suggestion = get_object_or_404(Suggestion, pk=pk, post__owner=request.user)
    context = {"post": suggestion.post, "result": suggestion}
    return render(request, "captions/suggestion.html", context)


@login_required
@require_POST
def suggestion_use(request, pk, number):
    suggestion = get_object_or_404(Suggestion, pk=pk, post__owner=request.user)
    if number >= len(suggestion.captions):
        raise Http404
    post = use_caption(suggestion, number)
    messages.success(request, "Caption saved. You can still edit it.")
    return redirect("post_detail", pk=post.pk)


@login_required
def suggestion_delete(request, pk):
    suggestion = get_object_or_404(Suggestion, pk=pk, post__owner=request.user)
    if request.method == "POST":
        suggestion.delete()
        messages.success(request, "Suggestion deleted.")
        return redirect("suggestion_list")
    return render(request, "captions/confirm_delete.html", {"object": suggestion})


@login_required
def dashboard(request):
    return render(request, "captions/dashboard.html", {"stats": dashboard_stats(request.user)})
