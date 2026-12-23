from django.contrib import messages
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
        messages.success(request, "Article added.")
        return redirect("article_detail", pk=article.pk)
    context = {"form": form, "heading": "Add an article"}
    return render(request, "news/form.html", context)


def article_update(request, pk):
    article = get_object_or_404(Article, pk=pk)
    form = ArticleForm(request.POST or None, instance=article)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Article updated.")
        return redirect("article_detail", pk=article.pk)
    context = {"form": form, "heading": "Edit article"}
    return render(request, "news/form.html", context)


def article_delete(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if request.method == "POST":
        article.delete()
        messages.success(request, "Article deleted.")
        return redirect("article_list")
    return render(request, "news/confirm_delete.html", {"object": article})
