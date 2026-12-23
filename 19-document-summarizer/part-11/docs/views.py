from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import DocumentForm, SignUpForm
from .models import Document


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
    documents = Document.objects.visible_to(request.user)
    return render(request, "docs/document_list.html", {"documents": documents})


def document_detail(request, pk):
    document = get_object_or_404(Document.objects.visible_to(request.user), pk=pk)
    return render(request, "docs/document_detail.html", {"document": document})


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
        document.delete()
        messages.success(request, "Document deleted.")
        return redirect("document_list")
    return render(request, "docs/confirm_delete.html", {"object": document})
