from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import DocumentForm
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


def document_list(request):
    documents = Document.objects.all()
    return render(request, "docs/document_list.html", {"documents": documents})


def document_detail(request, pk):
    document = get_object_or_404(Document, pk=pk)
    return render(request, "docs/document_detail.html", {"document": document})


def document_create(request):
    form = DocumentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        document = form.save()
        messages.success(request, "Document added.")
        return redirect("document_detail", pk=document.pk)
    context = {"form": form, "heading": "Add a document"}
    return render(request, "docs/form.html", context)


def document_update(request, pk):
    document = get_object_or_404(Document, pk=pk)
    form = DocumentForm(request.POST or None, instance=document)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Document updated.")
        return redirect("document_detail", pk=document.pk)
    context = {"form": form, "heading": "Edit document"}
    return render(request, "docs/form.html", context)


def document_delete(request, pk):
    document = get_object_or_404(Document, pk=pk)
    if request.method == "POST":
        document.delete()
        messages.success(request, "Document deleted.")
        return redirect("document_list")
    return render(request, "docs/confirm_delete.html", {"object": document})
