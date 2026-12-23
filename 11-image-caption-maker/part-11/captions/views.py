from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PostForm, SignUpForm
from .models import Post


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
    return render(request, "captions/post_list.html", {"posts": posts})


def post_detail(request, pk):
    post = get_object_or_404(Post.objects.visible_to(request.user), pk=pk)
    return render(request, "captions/post_detail.html", {"post": post})


@login_required
def post_create(request):
    form = PostForm(request.POST or None)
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
    form = PostForm(request.POST or None, instance=post)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Post updated.")
        return redirect("post_detail", pk=post.pk)
    context = {"form": form, "heading": "Edit post"}
    return render(request, "captions/form.html", context)


@login_required
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk, owner=request.user)
    if request.method == "POST":
        post.delete()
        messages.success(request, "Post deleted.")
        return redirect("post_list")
    return render(request, "captions/confirm_delete.html", {"object": post})
