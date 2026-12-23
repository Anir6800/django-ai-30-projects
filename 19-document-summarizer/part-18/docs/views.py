from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import DocumentForm, SignUpForm, UploadForm
from .models import Category, Document, Summary
from .services.history import create_summary
from .services.stats import dashboard_stats
from .services.summary import LENGTHS


def home(request):
    steps = [
        {"title": "Add a document", "text": "PDF, Word, text file or pasted text."},
        {"title": "Choose the length", "text": "Short, medium or long summary."},
        {"title": "Read the summary", "text": "With keywords and questions."},
    ]
    return render(request, "docs/home.html", {"steps": steps})


def about(request):
    return render(request, "docs/about.html")


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("document_list")
    context = {"form": form, "heading": "Create your account", "button": "Sign up"}
    return render(request, "docs/form.html", context)


def document_list(request):
    documents = Document.objects.visible_to(request.user).select_related("category")
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    if query:
        documents = documents.filter(Q(title__icontains=query) | Q(text__icontains=query))
    if category.isdecimal():
        documents = documents.filter(category=category)
    context = {
        "page": Paginator(documents, 4).get_page(request.GET.get("page")),
        "query": query, "category": category, "categories": Category.objects.all(),
    }
    return render(request, "docs/document_list.html", context)


def document_detail(request, pk):
    document = get_object_or_404(Document.objects.visible_to(request.user), pk=pk)
    context = {"document": document, "lengths": LENGTHS}
    return render(request, "docs/document_detail.html", context)


@login_required
def document_create(request):
    form = DocumentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        document = form.save(commit=False)
        document.owner = request.user
        document.save()
        messages.success(request, "Document added.")
        return redirect("document_detail", pk=document.pk)
    context = {"form": form, "heading": "Add a document"}
    return render(request, "docs/form.html", context)


@login_required
def document_update(request, pk):
    document = get_object_or_404(Document, pk=pk, owner=request.user)
    form = DocumentForm(request.POST or None, instance=document)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Document updated.")
        return redirect("document_detail", pk=document.pk)
    context = {"form": form, "heading": "Edit document"}
    return render(request, "docs/form.html", context)


@login_required
def document_delete(request, pk):
    document = get_object_or_404(Document, pk=pk, owner=request.user)
    if request.method == "POST":
        if document.file:
            document.file.delete(save=False)  # remove the file from the disk too
        document.delete()
        messages.success(request, "Document deleted.")
        return redirect("document_list")
    return render(request, "docs/confirm_delete.html", {"object": document})


@login_required
def document_upload(request):
    form = UploadForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        document = form.save(commit=False)
        document.owner = request.user
        document.save()
        messages.success(request, "Document uploaded.")
        return redirect("document_detail", pk=document.pk)
    context = {
        "form": form, "heading": "Upload a document", "button": "Upload",
        "note": "Only you can open the file. Do not upload identity cards or other secret papers.",
    }
    return render(request, "docs/form.html", context)


@login_required
def document_file(request, pk):
    """Sends the original file, but only to its owner."""
    document = get_object_or_404(Document, pk=pk, owner=request.user)
    if not document.file:
        raise Http404
    return FileResponse(document.file.open("rb"), as_attachment=True)


@login_required
@require_POST
def document_summary(request, pk):
    document = get_object_or_404(Document.objects.visible_to(request.user), pk=pk)
    length = request.POST.get("length")
    if length not in LENGTHS:
        length = "medium"
    use_ai = "use_ai" in request.POST  # a checkbox is sent only when it is ticked
    summary = create_summary(request.user, document, length, use_ai)
    return redirect("summary_detail", pk=summary.pk)


@login_required
def summary_list(request):
    summaries = request.user.summaries.select_related("document")
    query = request.GET.get("q", "").strip()
    if query:
        summaries = summaries.filter(document__title__icontains=query)
    page = Paginator(summaries, 10).get_page(request.GET.get("page"))
    return render(request, "docs/summary_list.html", {"page": page, "query": query})


@login_required
def summary_detail(request, pk):
    summary = get_object_or_404(Summary, pk=pk, owner=request.user)
    return render(request, "docs/summary_detail.html", {"summary": summary})


@login_required
def summary_delete(request, pk):
    summary = get_object_or_404(Summary, pk=pk, owner=request.user)
    if request.method == "POST":
        summary.delete()
        messages.success(request, "Summary deleted.")
        return redirect("summary_list")
    return render(request, "docs/confirm_delete.html", {"object": summary})


@login_required
def dashboard(request):
    return render(request, "docs/dashboard.html", {"stats": dashboard_stats(request.user)})
