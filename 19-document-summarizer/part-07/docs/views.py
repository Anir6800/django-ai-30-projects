from django.shortcuts import get_object_or_404, render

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
