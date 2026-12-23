from django.shortcuts import get_object_or_404, redirect, render

from .forms import ArticleForm
from .models import Article


def home(request):
    steps = [
        {"title": "Add a story", "text": "Paste text or the text of an RSS feed."},
        {"title": "Check the words", "text": "Marked words come with a reason."},
        {"title": "Decide yourself", "text": "Signs in the language are not proof."},
    ]
    return render(request, "news/home.html", {"steps": steps})


def about(request):
    return render(request, "news/about.html")


def article_list(request):
    articles = Article.objects.all()
    return render(request, "news/article_list.html", {"articles": articles})


def article_detail(request, pk):
    article = get_object_or_404(Article, pk=pk)
    return render(request, "news/article_detail.html", {"article": article})


def article_create(request):
    form = ArticleForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        article = form.save()
        return redirect("article_detail", pk=article.pk)
    context = {"form": form, "heading": "Add an article"}
    return render(request, "news/form.html", context)
