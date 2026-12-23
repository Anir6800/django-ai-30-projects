from django.shortcuts import get_object_or_404, render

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


def post_list(request):
    posts = Post.objects.select_related("topic")
    return render(request, "captions/post_list.html", {"posts": posts})


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    return render(request, "captions/post_detail.html", {"post": post})
