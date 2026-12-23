from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ArticleForm, FeedForm, SignUpForm
from .models import Category, Article, Report
from .services.reports import create_report
from .services.stats import dashboard_stats


def home(request):
    steps = [
        {"title": "Add a story", "text": "Paste text or the text of an RSS feed."},
        {"title": "Check the words", "text": "Marked words come with a reason."},
        {"title": "Decide yourself", "text": "Signs in the language are not proof."},
    ]
    return render(request, "news/home.html", {"steps": steps})


def about(request):
    return render(request, "news/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("article_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "news/form.html", context)


def article_list(request):
    articles = Article.objects.visible_to(request.user).select_related("category")
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    if query:
        articles = articles.filter(Q(title__icontains=query) | Q(text__icontains=query))
    if category.isdecimal():
        articles = articles.filter(category=category)
    context = {
        "page": Paginator(articles, 4).get_page(request.GET.get("page")),
        "query": query, "category": category, "categories": Category.objects.all(),
    }
    return render(request, "news/article_list.html", context)


def article_detail(request, pk):
    article = get_object_or_404(Article.objects.visible_to(request.user), pk=pk)
    return render(request, "news/article_detail.html", {"article": article})


@login_required
def article_create(request):
    form = ArticleForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        article = form.save(commit=False)
        article.owner = request.user
        article.save()
        messages.success(request, "Article added.")
        return redirect("article_detail", pk=article.pk)
    context = {"form": form, "heading": "Add an article"}
    return render(request, "news/form.html", context)


@login_required
def article_update(request, pk):
    article = get_object_or_404(Article, pk=pk, owner=request.user)
    form = ArticleForm(request.POST or None, instance=article)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Article updated.")
        return redirect("article_detail", pk=article.pk)
    context = {"form": form, "heading": "Edit article"}
    return render(request, "news/form.html", context)


@login_required
def article_delete(request, pk):
    article = get_object_or_404(Article, pk=pk, owner=request.user)
    if request.method == "POST":
        article.delete()
        messages.success(request, "Article deleted.")
        return redirect("article_list")
    return render(request, "news/confirm_delete.html", {"object": article})


@login_required
def article_import(request):
    form = FeedForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        category = form.cleaned_data["category"]
        added = 0
        for story in form.cleaned_data["feed"]:
            # The same story is not added two times for the same user.
            _, is_new = Article.objects.get_or_create(
                owner=request.user, title=story["title"], source_name=story["source_name"],
                defaults={"text": story["text"], "category": category},
            )
            added += is_new
        messages.success(request, f"New stories added: {added}.")
        return redirect("article_list")
    context = {
        "form": form, "heading": "Import stories from RSS", "button": "Import",
        "note": "Paste the text of an RSS feed. Stories are private and only for your own study.",
    }
    return render(request, "news/form.html", context)


@login_required
@require_POST
def article_check(request, pk):
    article = get_object_or_404(Article.objects.visible_to(request.user), pk=pk)
    # A checkbox is sent only when it is ticked.
    report = create_report(request.user, article, use_ai="use_ai" in request.POST)
    return redirect("report_detail", pk=report.pk)


@login_required
def report_list(request):
    reports = request.user.reports.select_related("article")
    query = request.GET.get("q", "").strip()
    if query:
        reports = reports.filter(article__title__icontains=query)
    page = Paginator(reports, 10).get_page(request.GET.get("page"))
    return render(request, "news/report_list.html", {"page": page, "query": query})


@login_required
def report_detail(request, pk):
    report = get_object_or_404(Report, pk=pk, owner=request.user)
    return render(request, "news/report_detail.html", {"report": report})


@login_required
def report_delete(request, pk):
    report = get_object_or_404(Report, pk=pk, owner=request.user)
    if request.method == "POST":
        report.delete()
        messages.success(request, "Report deleted.")
        return redirect("report_list")
    return render(request, "news/confirm_delete.html", {"object": report})


@login_required
def dashboard(request):
    return render(request, "news/dashboard.html", {"stats": dashboard_stats(request.user)})
